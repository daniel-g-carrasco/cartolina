/*
 * Selettore scorrevole per il menu di muOS (RG34XX SP). Libreria da caricare con LD_PRELOAD nel solo muxfrontend.
 *
 * Liste: la fascia della riga scelta scivola dalla riga vecchia alla nuova; quando invece è la lista a scorrere,
 * scivolano le righe sotto la fascia ferma. Posizioni, scelte e tempi di muOS non cambiano: la lista è sempre già
 * arrivata, solo il disegno la mostra in ritardo di qualche fotogramma. Il testo coperto dalla fascia è disegnato con
 * i colori della riga scelta e il resto con quelli normali, tagliati sul bordo della fascia, così si legge sempre.
 *
 * Menu principale: la cornice (la «mascotte» del tema) è una finestra che scivola sulla tabella tutta accesa. Il tema
 * deve avere image/scorrimento/<schermata>.png, grande quanto lo schermo; se manca, la griglia resta quella di muOS.
 *
 * Elenchi vuoti: il messaggio di muOS sta al centro dello schermo, e finirebbe a cavallo di un riquadro disegnato nello
 * sfondo per la sola lista. Se il tema ha image/scorrimento/<schermata>.png, finché l'elenco è vuoto lo sfondo è quello.
 *
 * Messaggi brevi («No Content Found»): muOS ne fissa la larghezza a 25 punti meno dello schermo, e la fascia sborda dalla
 * cornice degli elenchi. Con un tema che ha image/scorrimento è larga quanto la cornice e finisce sul suo filo in basso.
 *
 * Barre di Storage Space: larghe quanto l'elenco, che per muOS arriva al bordo dello schermo; qui si fermano alle righe.
 *
 * Figura a destra delle liste (copertine, console): la vecchia resta finché la nuova non è pronta, poi la nuova entra
 * dal basso scendendo e dall'alto salendo, e la vecchia esce dall'altra parte. Si muovono solo i pezzi che cambiano,
 * ognuno nel suo spazio: contorno, righe della targa, casa o anno uguali restano fermi.
 *
 * Le posizioni dentro le strutture valgono per i binari elencati in impronte.tsv: se le librerie caricate hanno un
 * altro build-id, o manca un simbolo, la libreria non fa niente.
 */
#define _GNU_SOURCE
#include <dirent.h>
#include <dlfcn.h>
#include <elf.h>
#include <link.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

#include "impronte.h"

/* Durata di un passo singolo. Tenendo premuto, ogni passo dura quanto l'intervallo tra le ripetizioni. */
#define DURATA_MS 160
#define RIPETIZIONE_MS 180
#define PRIMO_FOTOGRAMMA_MS 8  /* già percorsi nel primo fotogramma di un passo singolo */
#define FOTOGRAMMA_MS 14       /* tra il primo e il secondo muOS conta solo un paio di millisecondi: si pareggia */
#define SCATTO_MASSIMO_MS 24   /* se muOS si ferma a caricare un'immagine il movimento lo aspetta, non salta avanti */
#define PASSI_MASSIMI 2 /* oltre: ultima-prima riga, salti di pagina; si va dritti a destinazione */

#define SCALDA_OGNI_MS 60 /* una figura del menu principale per volta, a tasti fermi */
#define SCALDA_DOPO_MS 400
#define SCALDA_AL_PIU 32

#define FIGURE 3    /* a destra: quella scelta e quelle che stanno ancora uscendo */
#define PEZZI 16    /* zone della figura che si muovono da sole; se ne servono di più si muove tutta */
#define STACCO 10   /* colonne vuote che separano due pezzi: più di uno spazio tra parole */
#define TOLLERANZA 12 /* per canale: le schede ridimensionate non hanno due contorni identici */
#define BORDO 6      /* il contorno delle schede, che non conta nel dire se una riga è vuota */
#define SOTTILE 4    /* i fili della tabella e gli angoli smussati non si muovono: prendono subito i colori nuovi */
#define ALTA_SCRITTA 60 /* i pezzi più bassi sono scritte: scorrono intere, non solo le lettere diverse */

#define FILO 3 /* la cornice degli elenchi, che sta negli sfondi del tema, tutta fuori dalle righe */

#define INTERO 1024
#define RIGHE_NOTE 16
#define FANTASMI   3

typedef struct elemento elemento_t; /* mux_item_t */
typedef struct gruppo gruppo_t;     /* mux_focus_list_t */
typedef struct pittore pittore_t;   /* mux_painter_t */

typedef struct {
    int32_t sinistra, alto, destra, basso;
} rettangolo_t;

typedef struct {
    elemento_t *elemento;
    void *dati, *valore;
    int tipo;
} segnale_t;

typedef struct movimento movimento_t; /* mux_motion_t, 104 byte */
struct movimento {
    movimento_t *prossimo;
    void *bersaglio, *dati;
    void (*applica)(void *, int32_t);
    int32_t (*curva)(const movimento_t *);
    void (*fatto)(movimento_t *), (*finito)(movimento_t *);
    int32_t da, a;
    uint32_t tempo, attesa, ritorno, attesa_ritorno, attesa_ancora;
    uint16_t volte;
    int32_t valore, punto;
    uint32_t ultimo;
    bool avviato, torna, tolto;
};
_Static_assert(sizeof(movimento_t) == 104, "mux_motion_t");

typedef union {
    int32_t numero;
    const void *puntatore;
} valore_t;

typedef struct {
    uint32_t formato, larga, alta, misura;
    const uint8_t *dati;
} punti_t; /* mux_bitmap_t */
_Static_assert(offsetof(punti_t, dati) == 16, "mux_bitmap_t");

typedef struct {
    const void *fonte;
    const uint8_t *dati;
    void *suoi, *lettore;
    uint32_t formato, larga, alta;
    int da;
} lettura_t; /* mux_loading_t */
_Static_assert(sizeof(lettura_t) == 48, "mux_loading_t");

typedef struct {
    uint64_t opaco[16];
} aspetto_t; /* mux_box_look_t: 80 byte, qui con margine */

enum { SCELTO = 1 << 1 };
enum { SEGNALE_DISEGNO = 9, SEGNALE_DISEGNO_DOPO = 10, SEGNALE_TOLTO = 11 };
enum { TESTO_PUNTINI = 1 };
enum {
    LARGHEZZA = 1, ALTEZZA = 4, X = 5, Y = 6, DISPOSIZIONE = 8, MARGINE_SINISTRO = 11, MARGINE_DESTRO = 12,
    SPOSTA_X = 16, SPOSTA_Y = 17, CRESCITA = 22, TRASPARENZA = 65, MOTO = 71
};

#define FIGLI(e) (*(uint16_t *) ((char *) (e) + 84))
#define STATO(e) (*(uint16_t *) ((char *) (e) + 88))

/* Funzioni di muOS usate, cercate per nome all'avvio. */
#define FUNZIONI(F)                                                                                                    \
    F(void, mux_listen, (elemento_t *, int, void (*)(segnale_t *), void *))                                            \
    F(bool, mux_exists, (const elemento_t *))                                                                          \
    F(elemento_t *, mux_get_parent, (const elemento_t *))                                                              \
    F(elemento_t *, mux_get_child, (const elemento_t *, int32_t))                                                      \
    F(elemento_t *, mux_get_focused, (const gruppo_t *))                                                               \
    F(void, mux_get_rect, (const elemento_t *, rettangolo_t *))                                                        \
    F(bool, mux_get_own_look, (const elemento_t *, int, valore_t *, uint32_t))                                         \
    F(valore_t, mux_get_look, (const elemento_t *, uint32_t, int))                                                     \
    F(void, mux_set_look, (elemento_t *, int, valore_t, uint32_t))                                                     \
    F(uint8_t, mux_get_shown_alpha, (const elemento_t *, uint32_t))                                                    \
    F(void, mux_repaint, (const elemento_t *))                                                                         \
    F(pittore_t *, mux_signal_painter, (const segnale_t *))                                                            \
    F(void, mux_draw_item, (pittore_t *, elemento_t *))                                                                \
    F(void, mux_draw_box, (pittore_t *, const aspetto_t *, const rettangolo_t *))                                      \
    F(aspetto_t, paint_box_as, (const elemento_t *, uint32_t, uint16_t, uint8_t))                                      \
    F(bool, paint_narrow, (pittore_t *, const rettangolo_t *, rettangolo_t *))                                         \
    F(void, paint_restore, (pittore_t *, const rettangolo_t *))                                                        \
    F(void, layout_shift, (elemento_t *, int32_t, int32_t))                                                            \
    F(void, layout_run, (elemento_t *))                                                                                \
    F(void, mux_layout_now, (const elemento_t *))                                                                      \
    F(void, mux_set_position, (elemento_t *, int32_t, int32_t))                                                        \
    F(uint32_t, mux_get_order, (const elemento_t *))                                                                   \
    F(void, look_stale, (elemento_t *, bool, bool))                                                                    \
    F(int32_t, mux_screen_width, (void))                                                                               \
    F(int32_t, mux_screen_height, (void))                                                                              \
    F(void *, mux_timer_new, (uint32_t, void (*)(void *), void *))                                                     \
    F(void, mux_timer_stop, (void *))                                                                                  \
    F(void *, picture_find, (const void *, bool))                                                                      \
    F(void *, picture_texture, (void *))                                                                               \
    F(uint32_t, mux_clock, (void))                                                                                     \
    F(movimento_t *, mux_motion_start, (const movimento_t *))                                                          \
    F(bool, mux_motion_stop, (void *, void (*)(void *, int32_t)))                                                      \
    F(int32_t, mux_curve_bend, (const movimento_t *, uint32_t, uint32_t))                                              \
    F(int32_t, mux_curve_even, (const movimento_t *))                                                                  \
    F(elemento_t *, mux_box_new, (elemento_t *))                                                                       \
    F(elemento_t *, mux_text_new, (elemento_t *))                                                                      \
    F(elemento_t *, mux_image_new, (elemento_t *))                                                                     \
    F(void, mux_remove, (elemento_t *))                                                                                \
    F(bool, mux_is_kind, (const elemento_t *, const void *))                                                           \
    F(char *, mux_text_get, (const elemento_t *))                                                                      \
    F(void, mux_text_set, (elemento_t *, const char *))                                                                \
    F(void, mux_text_set_fit, (elemento_t *, int))                                                                     \
    F(const void *, mux_image_get, (const elemento_t *))                                                               \
    F(uint16_t, mux_image_get_zoom, (const elemento_t *))                                                              \
    F(void, mux_image_set_zoom, (elemento_t *, uint16_t))                                                              \
    F(bool, mux_image_open, (lettura_t *, const void *))                                                               \
    F(void, mux_image_close, (lettura_t *))                                                                            \
    F(void, mux_image_forget, (const void *))                                                                          \
    F(rettangolo_t, layout_content, (const elemento_t *))                                                              \
    F(punti_t *, mux_bitmap_new, (int32_t, int32_t, uint32_t))                                                         \
    F(void, mux_bitmap_free, (punti_t *))

/* Variabili e funzioni di muOS sostituite qui sotto. */
#define DATI(D)                                                                                                        \
    D(gruppo_t *, ui_group_panel)                                                                                      \
    D(elemento_t *, ui_pnl_grid)                                                                                       \
    D(elemento_t *, ui_img_wall)                                                                                       \
    D(elemento_t *, ui_screen)                                                                                         \
    D(char, current_wall)                                                                                              \
    D(char, mux_module)                                                                                                \
    D(const char *, theme_base)                                                                                        \
    D(char, mux_dim)                                                                                                   \
    D(elemento_t *, ui_pnl_content)                                                                                    \
    D(elemento_t *, ui_pnl_box)                                                                                        \
    D(elemento_t *, ui_img_box)                                                                                        \
    D(const punti_t, ui_img_blank)                                                                                     \
    D(int, grid_mode_enabled)                                                                                          \
    D(int, current_item_index)

static struct {
#define F(torna, nome, argomenti) torna(*nome) argomenti;
    FUNZIONI(F)
#undef F
#define D(tipo, nome) tipo *nome;
    DATI(D)
#undef D
    const void *mux_text_kind, *mux_image_kind;
    void (*guarda_lista)(elemento_t *);
    void (*scossa)(const gruppo_t *);
    void (*niente_scossa)(void);
    void (*segui)(elemento_t *, elemento_t *);
    void (*via_mascotte)(void);
    void (*metti_figura)(elemento_t *, const void *);
    void (*carica_figura)(elemento_t *, const char *const *);
    void (*muovi_lista)(const void *, int, int);
    void (*carica_sfondo)(elemento_t *, gruppo_t *, elemento_t *, int);
    void (*mostra_vuoto)(const char *, const char *);
    void (*togli_vuoto)(void);
    elemento_t *(*fai_messaggio)(const void *, const void *, elemento_t **);
    bool pronto;
} mu;

/* Un movimento da dove si è a dove si va: quota va da 0 a INTERO. Lo usano le liste e il menu principale. */
typedef struct {
    int32_t quota, punto;
    uint32_t ultimo;
    bool tenuto;
    void (*passo)(void);
} corsa_t;

/* Contenuto di una riga com'era all'ultimo disegno fermo: serve per la riga che muOS ricicla quando esce. */
typedef struct {
    char *testo, *figura;
    rettangolo_t posto_testo, posto_figura; /* rispetto all'alto della riga */
    uint16_t ingrandimento;
    bool valida;
} contenuto_t;

static struct {
    elemento_t *pannello, *riga;
    const gruppo_t *gruppo;
    int32_t alto_riga, passo;
    int indice;
    int32_t da_fascia, da_righe;
    bool dritto; /* il prossimo cambio non si anima */
    bool aperto; /* pannello con le righe già disegnate da qui */
    uint16_t figli;

    contenuto_t righe[RIGHE_NOTE], uscite[FANTASMI];
    int quante_righe, quante_uscite, lato_uscite;
    elemento_t *radice, *fantasma_testo[FANTASMI], *fantasma_figura[FANTASMI];
} s;

static void passo_lista(void);
static corsa_t lista = {.quota = INTERO, .passo = passo_lista};

#ifdef TRACCIA
static void traccia(const char *che, const int a, const int b) {
    static FILE *file;
    if (!file) file = fopen("/tmp/scorrimento.traccia", "w");
    if (!file) return;
    fprintf(file, "%u %s %d %d\n", mu.mux_clock(), che, a, b);
    fflush(file);
}
#else
#define traccia(che, a, b) ((void) 0)
#endif

/* ---- movimento ---- */

static int32_t manca(const corsa_t *corsa, const int32_t partenza) {
    const int32_t v = partenza * (INTERO - corsa->quota);
    return (v + (v < 0 ? -INTERO / 2 : INTERO / 2)) / INTERO;
}

static void avanza(void *bersaglio, const int32_t quota) {
    corsa_t *corsa = bersaglio;
    corsa->quota = quota;
    corsa->passo();
}

static int32_t curva(const movimento_t *movimento) {
    corsa_t *corsa = movimento->bersaglio;
    if (movimento->punto > corsa->punto + SCATTO_MASSIMO_MS)
        ((movimento_t *) movimento)->punto = corsa->punto + SCATTO_MASSIMO_MS;
    corsa->punto = movimento->punto;
    return corsa->tenuto ? mu.mux_curve_even(movimento) : mu.mux_curve_bend(movimento, 500, 950);
}

static void ferma(corsa_t *corsa) {
    mu.mux_motion_stop(corsa, avanza);
    corsa->quota = INTERO;
}

static void parti(corsa_t *corsa) {
    const uint32_t adesso = mu.mux_clock(), passati = adesso - corsa->ultimo;
    corsa->ultimo = adesso;
    corsa->tenuto = passati < RIPETIZIONE_MS;
    corsa->punto = corsa->tenuto ? 0 : PRIMO_FOTOGRAMMA_MS;
    movimento_t *movimento = mu.mux_motion_start(&(movimento_t) {
        .bersaglio = corsa,
        .applica = avanza,
        .curva = curva,
        .da = 0,
        .a = INTERO,
        .tempo = corsa->tenuto ? passati + PRIMO_FOTOGRAMMA_MS : DURATA_MS,
        .punto = corsa->punto,
    });
    if (!movimento) return;
    corsa->punto += FOTOGRAMMA_MS;
    movimento->punto = corsa->punto;
}

/* ---- liste ---- */

static int32_t resto(const int32_t partenza) {
    return manca(&lista, partenza);
}

static int32_t alto_di(const elemento_t *e) {
    rettangolo_t r;
    mu.mux_get_rect(e, &r);
    return r.alto;
}

/* ---- righe uscite ---- */

static void copia_testo(char **dove, const char *testo) {
    if (*dove && testo && strcmp(*dove, testo) == 0) return;
    free(*dove);
    *dove = testo ? strdup(testo) : NULL;
}

static void libera(contenuto_t *c) {
    free(c->testo);
    free(c->figura);
    *c = (contenuto_t) {0};
}

static rettangolo_t rispetto(const elemento_t *e, const int32_t alto) {
    rettangolo_t r;
    mu.mux_get_rect(e, &r);
    r.alto -= alto;
    r.basso -= alto;
    return r;
}

static void annota(contenuto_t *c, const elemento_t *riga) {
    const elemento_t *testo = mu.mux_get_child(riga, 0), *figura = mu.mux_get_child(riga, 1);
    c->valida = FIGLI(riga) == 2 && mu.mux_is_kind(testo, mu.mux_text_kind) && mu.mux_is_kind(figura, mu.mux_image_kind);
    if (!c->valida) return;
    const int32_t alto = alto_di(riga);
    copia_testo(&c->testo, mu.mux_text_get(testo));
    /* Solo figure da file: le altre sono puntatori a memoria di muOS. */
    const char *figura_da = mu.mux_image_get(figura);
    copia_testo(&c->figura, figura_da && *figura_da >= ' ' && *figura_da <= '~' ? figura_da : NULL);
    c->posto_testo = rispetto(testo, alto);
    c->posto_figura = rispetto(figura, alto);
    c->ingrandimento = mu.mux_image_get_zoom(figura);
}

static void annota_righe(void) {
    const int quante = FIGLI(s.pannello);
    s.quante_righe = quante <= RIGHE_NOTE ? quante : 0;
    for (int i = 0; i < s.quante_righe; i++)
        annota(&s.righe[i], mu.mux_get_child(s.pannello, i));
}

static void sposta_contenuto(contenuto_t *a, contenuto_t *da) {
    libera(a);
    *a = *da;
    *da = (contenuto_t) {0};
}

/* Le righe erano salite (passi > 0) o scese (< 0): mette da parte quelle uscite, la più vicina alla lista per prima. */
static void metti_da_parte(const int passi) {
    if (!passi) return;
    const int lato = passi > 0 ? 1 : -1, quante = abs(passi);
    if (lato != s.lato_uscite) s.quante_uscite = 0;
    s.lato_uscite = lato;
    if (quante > s.quante_righe || quante > FANTASMI) {
        s.quante_uscite = 0;
        return;
    }
    for (int i = FANTASMI - 1; i >= quante; i--)
        sposta_contenuto(&s.uscite[i], &s.uscite[i - quante]);
    for (int i = 0; i < quante; i++)
        sposta_contenuto(&s.uscite[i], &s.righe[lato > 0 ? quante - 1 - i : s.quante_righe - quante + i]);
    s.quante_uscite = s.quante_uscite + quante < FANTASMI ? s.quante_uscite + quante : FANTASMI;
}

static void vesti(elemento_t *fantasma, const elemento_t *modello) {
    for (int p = 1; p < MOTO; p++) {
        if (p <= DISPOSIZIONE || p == SPOSTA_X || p == SPOSTA_Y || p == CRESCITA) continue;
        mu.mux_set_look(fantasma, p, mu.mux_get_look(modello, 0, p), 0);
    }
}

static void metti_a_posto(elemento_t *fantasma, const rettangolo_t *posto) {
    mu.mux_set_look(fantasma, LARGHEZZA, (valore_t) {.numero = posto->destra - posto->sinistra + 1}, 0);
    mu.mux_set_look(fantasma, ALTEZZA, (valore_t) {.numero = posto->basso - posto->alto + 1}, 0);
    mu.mux_set_look(fantasma, X, (valore_t) {.numero = 0}, 0);
    mu.mux_set_look(fantasma, Y, (valore_t) {.numero = 0}, 0);
}

static void disegna_a(pittore_t *pittore, elemento_t *e, const int32_t x, const int32_t y) {
    rettangolo_t r;
    mu.mux_get_rect(e, &r);
    mu.layout_shift(e, x - r.sinistra, y - r.alto);
    mu.mux_draw_item(pittore, e);
    mu.layout_shift(e, r.sinistra - x, r.alto - y);
}

static void disegna_uscita(pittore_t *pittore, const int quale, const int32_t alto) {
    const contenuto_t *c = &s.uscite[quale];
    if (!c->valida) return;
    if (!s.radice) s.radice = mu.mux_box_new(NULL);
    if (!s.radice) return;
    if (!s.fantasma_testo[quale]) {
        s.fantasma_testo[quale] = mu.mux_text_new(s.radice);
        s.fantasma_figura[quale] = mu.mux_image_new(s.radice);
        /* La riga scelta qui è già dipinta con i colori normali: fa da modello. */
        vesti(s.fantasma_testo[quale], mu.mux_get_child(s.riga, 0));
        vesti(s.fantasma_figura[quale], mu.mux_get_child(s.riga, 1));
        mu.mux_text_set_fit(s.fantasma_testo[quale], TESTO_PUNTINI);
    }
    elemento_t *testo = s.fantasma_testo[quale], *figura = s.fantasma_figura[quale];

    const char *scritto = mu.mux_text_get(testo);
    if (!scritto || strcmp(scritto, c->testo ? c->testo : "") != 0) mu.mux_text_set(testo, c->testo ? c->testo : "");
    const char *mostrata = mu.mux_image_get(figura);
    if ((mostrata != NULL) != (c->figura != NULL) || (mostrata && strcmp(mostrata, c->figura) != 0))
        mu.metti_figura(figura, c->figura);
    mu.mux_image_set_zoom(figura, c->ingrandimento);
    metti_a_posto(testo, &c->posto_testo);
    metti_a_posto(figura, &c->posto_figura);
    mu.layout_run(s.radice);

    disegna_a(pittore, testo, c->posto_testo.sinistra, alto + c->posto_testo.alto);
    if (c->figura) disegna_a(pittore, figura, c->posto_figura.sinistra, alto + c->posto_figura.alto);
}

static void via_fantasmi(void) {
    if (s.radice && mu.mux_exists(s.radice)) mu.mux_remove(s.radice);
    s.radice = NULL;
    memset(s.fantasma_testo, 0, sizeof(s.fantasma_testo));
    memset(s.fantasma_figura, 0, sizeof(s.fantasma_figura));
    s.quante_uscite = 0;
}

static void passo_lista(void) {
    if (s.pannello && mu.mux_exists(s.pannello)) mu.mux_repaint(s.pannello);
}

static void ferma_lista(void) {
    ferma(&lista);
    s.da_fascia = s.da_righe = 0;
}

/* Confronta la lista con l'ultimo disegno e, se la scelta si è spostata di poco, fa partire il movimento. */
static void osserva(const gruppo_t *gruppo, elemento_t *riga) {
    rettangolo_t r;
    mu.mux_get_rect(riga, &r);
    const int indice = *mu.current_item_index;
    int32_t passo = r.basso - r.alto + 1;
    if (FIGLI(s.pannello) > 1) { /* con lo spazio tra le righe */
        const int32_t distanza = alto_di(mu.mux_get_child(s.pannello, 1)) - alto_di(mu.mux_get_child(s.pannello, 0));
        if (distanza > passo && distanza < 2 * passo) passo = distanza;
    }

    if (riga != s.riga || indice != s.indice || gruppo != s.gruppo) {
        const int salto = abs(indice - s.indice);
        bool anima = s.riga && riga != s.riga && gruppo == s.gruppo && !s.dritto && salto > 0 && salto <= PASSI_MASSIMI
                     && mu.mux_exists(s.riga) && mu.mux_get_parent(s.riga) == s.pannello;
        if (anima) {
            const int32_t salite = s.alto_riga - alto_di(s.riga);
            const int32_t righe = resto(s.da_righe) + salite;
            const int32_t fascia = s.alto_riga + resto(s.da_fascia) - r.alto;
            const int32_t limite = passo * (2 * PASSI_MASSIMI + 1) / 2;
            anima = abs(righe) <= limite && abs(fascia) <= limite;
            if (anima) {
                metti_da_parte((salite + (salite < 0 ? -passo / 2 : passo / 2)) / passo);
                s.da_fascia = fascia;
                s.da_righe = righe;
                traccia("parte", fascia, righe);
                parti(&lista);
            }
        }
        if (!anima) {
            traccia("dritto", indice, s.indice);
            ferma_lista();
            s.quante_uscite = 0;
            lista.ultimo = mu.mux_clock();
        }
        s.riga = riga;
        s.gruppo = gruppo;
        s.indice = indice;
    }
    s.dritto = false;
    s.alto_riga = r.alto;
    s.passo = passo;
    annota_righe();
}

/* ---- disegno ---- */

static uint32_t scelti_di(const elemento_t *riga) {
    uint32_t quali = STATO(riga) & SCELTO ? 1 : 0;
    for (int i = 0; i < FIGLI(riga) && i < 31; i++)
        if (STATO(mu.mux_get_child(riga, i)) & SCELTO) quali |= 2u << i;
    return quali;
}

/* Cambia lo stato solo per il disegno, senza avvisare muOS; gli aspetti si ricalcolano da soli. */
static void dipingi_scelti(elemento_t *riga, const uint32_t quali) {
    STATO(riga) = (uint16_t) ((STATO(riga) & ~SCELTO) | (quali & 1 ? SCELTO : 0));
    for (int i = 0; i < FIGLI(riga) && i < 31; i++) {
        elemento_t *figlio = mu.mux_get_child(riga, i);
        STATO(figlio) = (uint16_t) ((STATO(figlio) & ~SCELTO) | (quali & (2u << i) ? SCELTO : 0));
    }
    mu.look_stale(riga, true, false);
}

static bool incontra(rettangolo_t *dove, const rettangolo_t *a, const rettangolo_t *b) {
    dove->sinistra = a->sinistra > b->sinistra ? a->sinistra : b->sinistra;
    dove->alto = a->alto > b->alto ? a->alto : b->alto;
    dove->destra = a->destra < b->destra ? a->destra : b->destra;
    dove->basso = a->basso < b->basso ? a->basso : b->basso;
    return dove->sinistra <= dove->destra && dove->alto <= dove->basso;
}

static void disegna_normali(pittore_t *pittore, const rettangolo_t *dove) {
    rettangolo_t prima, r, comune;
    if (dove->alto > dove->basso || !mu.paint_narrow(pittore, dove, &prima)) return;
    const int quante = FIGLI(s.pannello);
    int32_t cima = INT32_MAX, fondo = INT32_MIN;
    for (int i = 0; i < quante; i++) {
        elemento_t *riga = mu.mux_get_child(s.pannello, i);
        mu.mux_get_rect(riga, &r);
        if (r.alto > r.basso) continue;
        if (r.alto < cima) cima = r.alto;
        if (r.basso > fondo) fondo = r.basso;
        if (incontra(&comune, &r, dove)) mu.mux_draw_item(pittore, riga);
    }
    for (int i = 0; i < s.quante_uscite && cima < fondo; i++) {
        const int32_t alto = s.lato_uscite > 0 ? cima - (i + 1) * s.passo : fondo + 1 + i * s.passo;
        if (alto <= dove->basso && alto + s.passo > dove->alto) disegna_uscita(pittore, i, alto);
    }
    mu.paint_restore(pittore, &prima);
}

static void disegna_fascia(
    pittore_t *pittore, const rettangolo_t *dentro, const rettangolo_t *fascia, elemento_t *scelta, const uint32_t scelti
) {
    rettangolo_t prima, r, comune;
    if (!incontra(&comune, dentro, fascia) || !mu.paint_narrow(pittore, &comune, &prima)) return;
    const aspetto_t aspetto = mu.paint_box_as(scelta, 0, SCELTO, mu.mux_get_shown_alpha(s.pannello, 0));
    mu.mux_draw_box(pittore, &aspetto, fascia);

    const int quante = FIGLI(s.pannello);
    for (int i = 0; i < quante; i++) {
        elemento_t *riga = mu.mux_get_child(s.pannello, i);
        rettangolo_t tutto;
        mu.mux_get_rect(riga, &r);
        if (!incontra(&comune, &r, fascia) || !mu.paint_narrow(pittore, &r, &tutto)) continue;
        const uint32_t suoi = scelti_di(riga);
        dipingi_scelti(riga, scelti);
        for (int k = 0; k < FIGLI(riga); k++)
            mu.mux_draw_item(pittore, mu.mux_get_child(riga, k));
        dipingi_scelti(riga, suoi);
        mu.paint_restore(pittore, &tutto);
    }
    mu.paint_restore(pittore, &prima);
}

static void disegna(pittore_t *pittore) {
    rettangolo_t dentro, fascia, r;
    mu.mux_get_rect(s.pannello, &dentro);
    mu.mux_get_rect(s.riga, &fascia);
    fascia.alto += resto(s.da_fascia);
    fascia.basso += resto(s.da_fascia);
    const int32_t righe = resto(s.da_righe);
    const int quante = FIGLI(s.pannello);

    /* Le righe fuori dal riquadro muOS le tiene trasparenti: quelle che ora si affacciano si mostrano. */
    struct {
        elemento_t *riga;
        valore_t prima;
    } accese[2 * PASSI_MASSIMI + 2];
    int quante_accese = 0;
    for (int i = 0; i < quante; i++) {
        elemento_t *riga = mu.mux_get_child(s.pannello, i);
        if (righe) mu.layout_shift(riga, 0, righe);
        mu.mux_get_rect(riga, &r);
        valore_t propria;
        if (quante_accese < (int) (sizeof(accese) / sizeof(*accese)) && r.basso > dentro.alto + 2
            && r.alto < dentro.basso - 2 && mu.mux_get_own_look(riga, TRASPARENZA, &propria, 0) && !propria.numero) {
            accese[quante_accese].riga = riga;
            accese[quante_accese++].prima = propria;
            mu.mux_set_look(riga, TRASPARENZA, (valore_t) {.numero = 255}, 0);
        }
    }

    const uint32_t scelti = scelti_di(s.riga);
    dipingi_scelti(s.riga, 0);
    rettangolo_t sopra = dentro, sotto = dentro;
    if (fascia.alto - 1 < sopra.basso) sopra.basso = fascia.alto - 1;
    if (fascia.basso + 1 > sotto.alto) sotto.alto = fascia.basso + 1;
    disegna_normali(pittore, &sopra);
    disegna_normali(pittore, &sotto);
    dipingi_scelti(s.riga, scelti);
    disegna_fascia(pittore, &dentro, &fascia, s.riga, scelti);

    for (int i = 0; i < quante_accese; i++)
        mu.mux_set_look(accese[i].riga, TRASPARENZA, accese[i].prima, 0);
    for (int i = 0; righe && i < quante; i++)
        mu.layout_shift(mu.mux_get_child(s.pannello, i), 0, -righe);
}

static void chiudi(void) {
    if (!s.aperto) return;
    s.aperto = false;
    FIGLI(s.pannello) = s.figli;
}

/* ---- figura a destra ---- */

/* Una figura come l'ha mostrata muOS. I pixel sono una copia: muOS libera i suoi appena ne arriva un'altra, e con certe
 * impostazioni (copertine a misura piena) dà solo il percorso del file. */
typedef struct {
    punti_t *punti;
    rettangolo_t posto;   /* sullo schermo, margini compresi */
    rettangolo_t dentro;  /* i soli pixel */
    elemento_t *fantasma; /* la ridisegna quando muOS ne mostra già un'altra; manca se non c'è figura */
} figura_t;

static struct {
    elemento_t *pannello, *immagine, *radice;
    figura_t figure[FIGURE]; /* la prima è quella scelta */
    rettangolo_t area, pezzi[PEZZI];
    int quanti_pezzi;
    int32_t da;  /* INTERO = l'altezza del pezzo; positivo se la nuova entra dal basso */
    int verso;   /* dell'ultimo tasto, finché non arriva la sua figura */
    bool iniziata, cambiata, in_arrivo, caricando, aperto;
    uint16_t figli;
} f;

static void passo_figura(void);
static corsa_t figura = {.quota = INTERO, .passo = passo_figura};

static void butta(figura_t *quale) {
    if (quale->fantasma && mu.mux_exists(quale->fantasma)) mu.mux_remove(quale->fantasma);
    if (quale->punti) {
        mu.mux_image_forget(quale->punti);
        mu.mux_bitmap_free(quale->punti);
    }
    *quale = (figura_t) {0};
}

static void butta_vecchie(const int da) {
    for (int i = da; i < FIGURE; i++)
        butta(&f.figure[i]);
}

static bool vuota(const void *fonte) {
    return !fonte || fonte == mu.ui_img_blank;
}

static figura_t fotografa(const elemento_t *immagine) {
    figura_t nuova = {0};
    const void *fonte = mu.mux_image_get(immagine);
    if (vuota(fonte)) return nuova;
    mu.mux_get_rect(immagine, &nuova.posto);
    nuova.dentro = mu.layout_content(immagine);
    lettura_t letta;
    if (!mu.mux_image_open(&letta, fonte)) return nuova;
    if (letta.dati) nuova.punti = mu.mux_bitmap_new((int32_t) letta.larga, (int32_t) letta.alta, letta.formato);
    if (nuova.punti) memcpy((void *) nuova.punti->dati, letta.dati, nuova.punti->misura);
    mu.mux_image_close(&letta);
    if (!nuova.punti) return nuova;
    if (!f.radice) f.radice = mu.mux_box_new(NULL);
    nuova.fantasma = f.radice ? mu.mux_image_new(f.radice) : NULL;
    if (!nuova.fantasma) return nuova;
    vesti(nuova.fantasma, immagine);
    mu.metti_figura(nuova.fantasma, nuova.punti);
    mu.mux_image_set_zoom(nuova.fantasma, mu.mux_image_get_zoom(immagine));
    metti_a_posto(nuova.fantasma, &nuova.posto);
    mu.layout_run(f.radice);
    return nuova;
}

static bool stesso_posto(const rettangolo_t *a, const rettangolo_t *b) {
    return a->sinistra == b->sinistra && a->alto == b->alto && a->destra == b->destra && a->basso == b->basso;
}

static bool stessa_forma(const figura_t *a, const figura_t *b) {
    return a->punti && b->punti && a->punti->formato == b->punti->formato && a->punti->larga == b->punti->larga
           && a->punti->alta == b->punti->alta && stesso_posto(&a->dentro, &b->dentro);
}

static bool uguali(const figura_t *a, const figura_t *b) {
    if (!a->fantasma || !b->fantasma) return a->fantasma == b->fantasma;
    return stessa_forma(a, b) && memcmp(a->punti->dati, b->punti->dati, a->punti->misura) == 0;
}

static uint32_t colore(const int quale, const int x, const int y) {
    const punti_t *punti = f.figure[quale].punti;
    const uint32_t c = ((const uint32_t *) punti->dati)[y * (int) punti->larga + x];
    return c >> 24 ? c : 0; /* trasparente è trasparente, di qualunque colore */
}

static bool simili(const uint32_t a, const uint32_t b) {
    if (a == b) return true;
    for (int i = 0; i < 32; i += 8)
        if (abs((int) (a >> i & 255) - (int) (b >> i & 255)) > TOLLERANZA) return false;
    return true;
}

/* Un pezzo, in coordinate della figura: se è uguale in tutte resta fermo, altrimenti si muove ciò che cambia. */
static bool aggiungi_pezzo(rettangolo_t pezzo) {
    if (pezzo.basso - pezzo.alto < SOTTILE || pezzo.destra - pezzo.sinistra < SOTTILE) return true;
    rettangolo_t cambia = {INT32_MAX, INT32_MAX, -1, -1};
    for (int i = 1; i < FIGURE && f.figure[i].punti; i++)
        for (int y = pezzo.alto; y <= pezzo.basso; y++)
            for (int x = pezzo.sinistra; x <= pezzo.destra; x++) {
                if (simili(colore(0, x, y), colore(i, x, y))) continue;
                if (x < cambia.sinistra) cambia.sinistra = x;
                if (x > cambia.destra) cambia.destra = x;
                if (y < cambia.alto) cambia.alto = y;
                if (y > cambia.basso) cambia.basso = y;
            }
    if (cambia.destra < 0) return true;
    if (f.quanti_pezzi == PEZZI) return false;
    if (pezzo.basso - pezzo.alto + 1 > ALTA_SCRITTA) pezzo = cambia;
    const rettangolo_t *dentro = &f.figure[0].dentro;
    f.pezzi[f.quanti_pezzi++] = (rettangolo_t) {
        pezzo.sinistra + dentro->sinistra, pezzo.alto + dentro->alto, pezzo.destra + dentro->sinistra,
        pezzo.basso + dentro->alto
    };
    return true;
}

/* Riga che separa due pezzi: identica in tutte le figure e, contorno a parte, di un colore solo. */
static bool riga_vuota(const int y) {
    const int larga = (int) f.figure[0].punti->larga;
    const uint32_t c = colore(0, BORDO, y);
    for (int i = 0; i < FIGURE && f.figure[i].punti; i++)
        for (int x = 0; x < larga; x++)
            if (!simili(colore(i, x, y), x < BORDO || x >= larga - BORDO ? colore(0, x, y) : c)) return false;
    return true;
}

static bool colonna_vuota(const int x, const int alto, const int basso) {
    const uint32_t c = colore(0, x, alto);
    for (int i = 0; i < FIGURE && f.figure[i].punti; i++)
        for (int y = alto; y <= basso; y++)
            if (!simili(colore(i, x, y), c)) return false;
    return true;
}

/* Taglia le figure in fasce, e le fasce basse, che sono scritte, in colonne. */
static bool taglia_in_pezzi(void) {
    const int larga = (int) f.figure[0].punti->larga, alta = (int) f.figure[0].punti->alta;
    if (larga <= 2 * BORDO) return false;
    for (int y = 0, alto = -1; y <= alta; y++) {
        const bool piena = y < alta && !riga_vuota(y);
        if (piena && alto < 0) alto = y;
        if (piena || alto < 0) continue;
        if (y - alto > ALTA_SCRITTA) {
            if (!aggiungi_pezzo((rettangolo_t) {0, alto, larga - 1, y - 1})) return false;
        } else {
            for (int x = 0, da = -1, fino = -1; x <= larga; x++) {
                const bool piene = x < larga && !colonna_vuota(x, alto, y - 1);
                if (da >= 0 && (x == larga || (piene && x - fino > STACCO))) {
                    if (!aggiungi_pezzo((rettangolo_t) {da, alto, fino, y - 1})) return false;
                    da = -1;
                }
                if (!piene) continue;
                if (da < 0) da = x;
                fino = x;
            }
        }
        alto = -1;
    }
    return true;
}

static void prepara_pezzi(void) {
    bool confrontabili = true, prima = true;
    for (int i = 0; i < FIGURE; i++) {
        const figura_t *q = &f.figure[i];
        if (!q->fantasma) {
            confrontabili &= i > 1; /* la terza può mancare, le prime due no: è un'entrata o un'uscita */
            continue;
        }
        if (i) confrontabili &= stessa_forma(&f.figure[0], q);
        if (prima) f.area = q->posto;
        prima = false;
        if (q->posto.sinistra < f.area.sinistra) f.area.sinistra = q->posto.sinistra;
        if (q->posto.alto < f.area.alto) f.area.alto = q->posto.alto;
        if (q->posto.destra > f.area.destra) f.area.destra = q->posto.destra;
        if (q->posto.basso > f.area.basso) f.area.basso = q->posto.basso;
    }
    f.quanti_pezzi = 0;
    if (confrontabili && taglia_in_pezzi()) return;
    f.pezzi[0] = f.area;
    f.quanti_pezzi = 1;
}

/* Un catalogo con più figure per gioco (viewport) o una transizione di muOS: ci pensa muOS. */
static bool tocca_a_muos(void) {
    if (*mu.grid_mode_enabled || mu.mux_get_shown_alpha(f.pannello, 0) != 255
        || mu.mux_get_look(f.pannello, 0, SPOSTA_X).numero || mu.mux_get_look(f.pannello, 0, SPOSTA_Y).numero)
        return true;
    for (int i = 0; i < FIGLI(f.pannello); i++) {
        const elemento_t *altro = mu.mux_get_child(f.pannello, i);
        if (altro == f.immagine) continue;
        for (int k = 0; k < FIGLI(altro); k++) {
            const elemento_t *figlio = mu.mux_get_child(altro, k);
            if (mu.mux_is_kind(figlio, mu.mux_image_kind) && !vuota(mu.mux_image_get(figlio))) return true;
        }
    }
    return false;
}

static bool da_schermo_intero(const figura_t *quale) {
    return quale->fantasma && quale->posto.destra - quale->posto.sinistra > mu.mux_screen_width() * 3 / 4;
}

/* muOS ha cambiato figura: la confronta con quella mostrata e, se è diversa, fa partire il movimento. */
static void guarda_figura(void) {
    f.cambiata = false;
    figura_t nuova = fotografa(f.immagine);
    traccia("figura", nuova.posto.sinistra, nuova.posto.destra);
    if (f.iniziata && uguali(&nuova, &f.figure[0])) {
        butta(&nuova);
        f.verso = 0;
        return;
    }
    const bool anima = f.iniziata && f.verso && !da_schermo_intero(&nuova) && !da_schermo_intero(&f.figure[0]);
    int32_t manca_ancora = anima ? manca(&figura, f.da) : 0;
    /* Tenendo premuto si tengono solo le ultime: niente coda da smaltire. */
    if (manca_ancora > INTERO) manca_ancora = INTERO;
    if (manca_ancora < -INTERO) manca_ancora = -INTERO;
    /* Se il verso si inverte, la nuova prende il posto di quella che stava uscendo. */
    if (!anima) butta_vecchie(0);
    else if (!manca_ancora || (manca_ancora > 0) != (f.verso > 0)) butta_vecchie(1);
    butta_vecchie(FIGURE - 1);
    memmove(&f.figure[1], &f.figure[0], sizeof(f.figure[0]) * (FIGURE - 1));
    f.figure[0] = nuova;
    f.iniziata = true;
    if (anima) {
        f.da = f.verso * INTERO + manca_ancora;
        prepara_pezzi();
        traccia("entra", f.da, f.quanti_pezzi);
        parti(&figura);
    } else {
        ferma(&figura);
        f.da = 0;
    }
    f.verso = 0;
}

static void passo_figura(void) {
    if (figura.quota >= INTERO) {
        f.da = 0;
        butta_vecchie(1);
    }
    if (f.pannello && mu.mux_exists(f.pannello)) mu.mux_repaint(f.pannello);
}

static void disegna_figura(pittore_t *pittore, const int quale, const rettangolo_t *dove, const int32_t spostata) {
    const figura_t *q = &f.figure[quale];
    rettangolo_t prima;
    if (!q->fantasma || !mu.paint_narrow(pittore, dove, &prima)) return;
    disegna_a(pittore, q->fantasma, q->posto.sinistra, q->posto.alto + spostata);
    mu.paint_restore(pittore, &prima);
}

static void disegna_pezzo(pittore_t *pittore, const rettangolo_t *pezzo, const int32_t ancora, const int verso) {
    const int32_t alto = pezzo->basso - pezzo->alto + 1;
    const int32_t entra = (ancora * alto + (ancora < 0 ? -INTERO / 2 : INTERO / 2)) / INTERO;
    for (int i = 0; i < FIGURE; i++) {
        const int32_t spostata = entra - verso * i * alto;
        rettangolo_t suo = *pezzo, visto;
        suo.alto += spostata;
        suo.basso += spostata;
        if (incontra(&visto, &suo, pezzo)) disegna_figura(pittore, i, &visto, spostata);
    }
}

/* Ciò che non si muove: l'area della figura meno i pezzi, a strisce. */
static void disegna_fermo(pittore_t *pittore) {
    for (int32_t y = f.area.alto, fino; y <= f.area.basso; y = fino + 1) {
        fino = f.area.basso;
        for (int i = 0; i < f.quanti_pezzi; i++) {
            const rettangolo_t *p = &f.pezzi[i];
            if (p->alto > y && p->alto - 1 < fino) fino = p->alto - 1;
            if (p->alto <= y && p->basso >= y && p->basso < fino) fino = p->basso;
        }
        for (int32_t x = f.area.sinistra; x <= f.area.destra;) {
            const rettangolo_t *vicino = NULL;
            for (int i = 0; i < f.quanti_pezzi; i++) {
                const rettangolo_t *p = &f.pezzi[i];
                if (p->alto <= y && p->basso >= y && p->destra >= x && (!vicino || p->sinistra < vicino->sinistra))
                    vicino = p;
            }
            const rettangolo_t striscia = {x, y, vicino ? vicino->sinistra - 1 : f.area.destra, fino};
            if (striscia.sinistra <= striscia.destra) disegna_figura(pittore, 0, &striscia, 0);
            if (!vicino) break;
            x = vicino->destra + 1;
        }
    }
}

static void chiudi_figura(void) {
    if (!f.aperto) return;
    f.aperto = false;
    FIGLI(f.pannello) = f.figli;
}

static void figura_al_disegno(segnale_t *segnale) {
    if (segnale->elemento != f.pannello) return;
    chiudi_figura();
    if (tocca_a_muos()) {
        if (f.iniziata) {
            ferma(&figura);
            butta_vecchie(0);
            f.iniziata = false;
        }
        return;
    }
    const bool aspetta = f.cambiata && f.in_arrivo && vuota(mu.mux_image_get(f.immagine));
    if (aspetta) traccia("aspetta", f.figure[0].fantasma != NULL, 0);
    if (f.cambiata && !aspetta) guarda_figura();

    const int32_t ancora = manca(&figura, f.da);
    if (!ancora && !(aspetta && f.figure[0].fantasma)) return;
    pittore_t *pittore = mu.mux_signal_painter(segnale);
    if (ancora) {
        traccia("scorre", ancora, f.quanti_pezzi);
        disegna_fermo(pittore);
        for (int i = 0; i < f.quanti_pezzi; i++)
            disegna_pezzo(pittore, &f.pezzi[i], ancora, f.da > 0 ? 1 : -1);
    } else {
        disegna_figura(pittore, 0, &f.figure[0].posto, 0);
    }
    f.figli = FIGLI(f.pannello);
    FIGLI(f.pannello) = 0;
    f.aperto = true;
}

static void figura_disegnata(segnale_t *segnale) {
    if (segnale->elemento == f.pannello) chiudi_figura();
}

static void figura_tolta(segnale_t *segnale) {
    if (segnale->elemento != f.pannello) return;
    chiudi_figura();
    ferma(&figura);
    butta_vecchie(0);
    if (f.radice && mu.mux_exists(f.radice)) mu.mux_remove(f.radice);
    memset(&f, 0, sizeof(f));
}

/* Chiamata dal disegno della lista: a quel punto muOS ha finito di costruire la schermata. */
static void segui_figura(void) {
    elemento_t *pannello = *mu.ui_pnl_box;
    if (!pannello || pannello == f.pannello || !mu.mux_exists(pannello)) return;
    f.pannello = pannello;
    f.immagine = *mu.ui_img_box;
    mu.mux_listen(pannello, SEGNALE_DISEGNO, figura_al_disegno, NULL);
    mu.mux_listen(pannello, SEGNALE_DISEGNO_DOPO, figura_disegnata, NULL);
    mu.mux_listen(pannello, SEGNALE_TOLTO, figura_tolta, NULL);
    if (!tocca_a_muos()) guarda_figura();
}

/* ---- disegno della lista ---- */

static void al_disegno(segnale_t *segnale) {
    if (segnale->elemento != s.pannello) return;
    chiudi();
    const gruppo_t *gruppo = *mu.ui_group_panel;
    elemento_t *riga = *mu.grid_mode_enabled || !gruppo ? NULL : mu.mux_get_focused(gruppo);
    if (!riga || mu.mux_get_parent(riga) != s.pannello) {
        if (s.riga) ferma_lista();
        s.riga = NULL;
        return;
    }
    segui_figura();
    osserva(gruppo, riga);
    if (lista.quota >= INTERO || (!s.da_fascia && !s.da_righe)) return;

    traccia("quadro", resto(s.da_fascia), resto(s.da_righe));
    disegna(mu.mux_signal_painter(segnale));
    /* Le righe sono già disegnate: muOS salta le sue fino alla fine di questo pannello. */
    s.figli = FIGLI(s.pannello);
    FIGLI(s.pannello) = 0;
    s.aperto = true;
}

static void dopo_il_disegno(segnale_t *segnale) {
    if (segnale->elemento == s.pannello) chiudi();
}

static void pannello_tolto(segnale_t *segnale) {
    if (segnale->elemento != s.pannello) return;
    chiudi();
    ferma_lista();
    via_fantasmi();
    s.pannello = s.riga = NULL;
}

/* ---- menu principale ---- */

static struct {
    elemento_t *griglia, *cornice, *radice, *accese;
    int32_t margine_x, margine_y, larga, alta; /* la cella rispetto alla cornice */
    int32_t origine_x, origine_y;              /* da posizione chiesta a muOS a posizione sullo schermo */
    int32_t da_x, da_y, a_x, a_y;
    bool aperta;
    uint16_t figli;
} l;

/* A ogni voce muOS cambia sfondo e figura grande: la prima volta li legge dalla scheda e il disegno si ferma per 40 ms,
 * proprio mentre la cornice parte. Si leggono prima, uno per volta, quando nessuno preme tasti. */
static struct {
    void *orologio;
    char *figure[SCALDA_AL_PIU];
    int quante, fatte;
} caldo;

static void passo_cornice(void);
static corsa_t cornice = {.quota = INTERO, .passo = passo_cornice};

static void passo_cornice(void) {
    if (!l.cornice || !mu.mux_exists(l.cornice)) return;
    const int32_t x = l.a_x + manca(&cornice, l.da_x), y = l.a_y + manca(&cornice, l.da_y);
    traccia("cornice", x, y);
    mu.mux_set_position(l.cornice, x - l.origine_x, y - l.origine_y);
}

static void elenca_vicine(const elemento_t *immagine) {
    const char *mostrata = immagine ? mu.mux_image_get(immagine) : NULL, *nome;
    if (!mostrata || *mostrata != '/') return;
    const int cartella = (int) ((nome = strrchr(mostrata, '/')) - mostrata);
    char dove[1024];
    snprintf(dove, sizeof(dove), "%.*s", cartella, mostrata);
    DIR *elenco = opendir(dove);
    if (!elenco) return;
    for (const struct dirent *file; (file = readdir(elenco)) && caldo.quante < SCALDA_AL_PIU;) {
        const char *tipo = strrchr(file->d_name, '.');
        if (!tipo || strcmp(tipo, ".png") != 0 || strcmp(file->d_name, nome + 1) == 0) continue;
        if (asprintf(&caldo.figure[caldo.quante], "%s/%s", dove, file->d_name) > 0) caldo.quante++;
    }
    closedir(elenco);
}

static void smetti_di_scaldare(void) {
    if (caldo.orologio) mu.mux_timer_stop(caldo.orologio);
    caldo.orologio = NULL;
    for (int i = 0; i < caldo.quante; i++)
        free(caldo.figure[i]);
    caldo.quante = caldo.fatte = 0;
}

static void scalda(void *orologio) {
    (void) orologio;
    if (cornice.quota < INTERO || mu.mux_clock() - cornice.ultimo < SCALDA_DOPO_MS) return;
    if (!caldo.quante) {
        elenca_vicine(*mu.ui_img_box);
        elenca_vicine(*mu.ui_img_wall);
    }
    if (caldo.fatte < caldo.quante) {
        void *figura = mu.picture_find(caldo.figure[caldo.fatte++], false);
        if (figura) mu.picture_texture(figura);
        traccia("scalda", caldo.fatte, caldo.quante);
    }
    if (caldo.fatte >= caldo.quante) smetti_di_scaldare();
}

static void chiudi_griglia(void) {
    if (!l.aperta) return;
    l.aperta = false;
    FIGLI(l.griglia) = l.figli;
}

static void spegni_cornice(void) {
    chiudi_griglia();
    smetti_di_scaldare();
    if (l.cornice) ferma(&cornice);
    if (l.radice && mu.mux_exists(l.radice)) mu.mux_remove(l.radice);
    l.cornice = l.radice = l.accese = NULL;
}

/* Le celle di muOS, che si accendono sfumando, non si disegnano: al loro posto la finestra sulla tabella accesa.
 * La cornice sta subito sopra la griglia e copre il bordo della finestra, che le sta attaccata per costruzione. */
static void griglia_al_disegno(segnale_t *segnale) {
    if (segnale->elemento != l.griglia || !l.cornice) return;
    chiudi_griglia();
    l.figli = FIGLI(l.griglia);
    FIGLI(l.griglia) = 0;
    l.aperta = true;
}

static void griglia_disegnata(segnale_t *segnale) {
    if (segnale->elemento != l.griglia || !l.aperta) return;
    chiudi_griglia();
    if (!mu.mux_exists(l.cornice)) return;
    rettangolo_t finestra, prima;
    mu.mux_get_rect(l.cornice, &finestra);
    finestra.sinistra += l.margine_x;
    finestra.alto += l.margine_y;
    finestra.destra = finestra.sinistra + l.larga - 1;
    finestra.basso = finestra.alto + l.alta - 1;
    pittore_t *pittore = mu.mux_signal_painter(segnale);
    if (!mu.paint_narrow(pittore, &finestra, &prima)) return;
    traccia("vista", finestra.sinistra, finestra.alto);
    mu.mux_draw_item(pittore, l.accese);
    mu.paint_restore(pittore, &prima);
}

static void griglia_tolta(segnale_t *segnale) {
    if (segnale->elemento != l.griglia) return;
    spegni_cornice();
    l.griglia = NULL;
}

/* Da un'immagine del tema a quella che la stessa schermata ha per questa libreria, .../image/scorrimento/<schermata>.png.
 * Il nome della schermata sta fra `cartella` e `dopo`: /image/menu/<schermata>/mascot.png, /image/wall/<schermata>.png */
static bool trova_accanto(const char *immagine, const char *cartella, const char dopo, char *dove, const size_t misura) {
    const char *qui = immagine && *immagine == '/' ? strstr(immagine, cartella) : NULL;
    if (!qui) return false;
    const char *schermata = qui + strlen(cartella), *fine = strpbrk(schermata, "/.");
    if (!fine || *fine != dopo) return false;
    const int scritti = snprintf(
        dove, misura, "%.*s/image/scorrimento/%.*s.png", (int) (qui - immagine), immagine, (int) (fine - schermata),
        schermata
    );
    return scritti > 0 && (size_t) scritti < misura && access(dove, R_OK) == 0;
}

/* muOS ha appena creato la cornice sulla cella scelta: da qui in poi la muove questa libreria. */
static void accendi_cornice(elemento_t *schermo, elemento_t *cella) {
    elemento_t *griglia = *mu.ui_pnl_grid;
    if (!griglia || !cella || mu.mux_get_parent(cella) != griglia) return;
    elemento_t *mascotte = mu.mux_get_child(schermo, (int32_t) mu.mux_get_order(griglia) + 1);
    char accese[1024];
    if (!mu.mux_is_kind(mascotte, mu.mux_image_kind) || !trova_accanto(mu.mux_image_get(mascotte), "/image/menu/", '/', accese, sizeof(accese)))
        return;

    rettangolo_t c, m;
    mu.mux_layout_now(schermo);
    mu.mux_get_rect(cella, &c);
    mu.mux_get_rect(mascotte, &m);
    /* La finestra deve stare tutta sotto la cornice, che è ciò che muOS ridisegna quando si sposta. */
    if (c.sinistra < m.sinistra || c.alto < m.alto || c.destra > m.destra || c.basso > m.basso) return;

    spegni_cornice();
    l.radice = mu.mux_box_new(NULL);
    l.accese = l.radice ? mu.mux_image_new(l.radice) : NULL;
    if (!l.accese) return;
    mu.metti_figura(l.accese, accese);
    metti_a_posto(l.accese, &(rettangolo_t) {0, 0, mu.mux_screen_width() - 1, mu.mux_screen_height() - 1});
    mu.layout_run(l.radice);

    l.cornice = mascotte;
    l.margine_x = c.sinistra - m.sinistra;
    l.margine_y = c.alto - m.alto;
    l.larga = c.destra - c.sinistra + 1;
    l.alta = c.basso - c.alto + 1;
    l.origine_x = m.sinistra - mu.mux_get_look(mascotte, 0, X).numero;
    l.origine_y = m.alto - mu.mux_get_look(mascotte, 0, Y).numero;
    l.a_x = m.sinistra;
    l.a_y = m.alto;
    l.da_x = l.da_y = 0;
    if (griglia != l.griglia) {
        l.griglia = griglia;
        mu.mux_listen(griglia, SEGNALE_DISEGNO, griglia_al_disegno, NULL);
        mu.mux_listen(griglia, SEGNALE_DISEGNO_DOPO, griglia_disegnata, NULL);
        mu.mux_listen(griglia, SEGNALE_TOLTO, griglia_tolta, NULL);
    }
    mu.mux_repaint(griglia);
    cornice.ultimo = mu.mux_clock();
    caldo.orologio = mu.mux_timer_new(SCALDA_OGNI_MS, scalda, NULL);
    traccia("lente", l.larga, l.alta);
}

static void sposta_cornice(elemento_t *cella) {
    rettangolo_t c, m;
    mu.mux_layout_now(cella);
    mu.mux_get_rect(cella, &c);
    mu.mux_get_rect(l.cornice, &m);
    const int32_t a_x = c.sinistra - l.margine_x, a_y = c.alto - l.margine_y;
    if (a_x == l.a_x && a_y == l.a_y) return;
    l.a_x = a_x;
    l.a_y = a_y;
    l.da_x = m.sinistra - a_x;
    l.da_y = m.alto - a_y;
    traccia("sposta", l.da_x, l.da_y);
    parti(&cornice);
}

/* ---- elenchi vuoti ---- */

static elemento_t *vuoto; /* lo schermo che mostra il messaggio */

static void schermo_tolto(segnale_t *segnale) {
    if (segnale->elemento == vuoto) vuoto = NULL;
}

/* muOS crede che lo sfondo sia ancora il suo, current_wall: per rimetterlo basta quello. */
static void sfondo_vuoto(void) {
    char largo[1024];
    if (vuoto && vuoto == *mu.ui_screen && trova_accanto(mu.current_wall, "/image/wall/", '.', largo, sizeof(largo)))
        mu.metti_figura(*mu.ui_img_wall, largo);
}

/* ---- funzioni di muOS sostituite ---- */

/* Explore mostra il messaggio prima di caricare lo sfondo, Collection e History dopo: si guarda in tutti e due i momenti. */
__attribute__((visibility("default"))) void empty_state_show(const char *titolo, const char *consiglio) {
    if (!mu.mostra_vuoto) return;
    mu.mostra_vuoto(titolo, consiglio);
    if (!mu.pronto || !*mu.ui_screen) return;
    if (vuoto != *mu.ui_screen) mu.mux_listen(*mu.ui_screen, SEGNALE_TOLTO, schermo_tolto, NULL);
    vuoto = *mu.ui_screen;
    sfondo_vuoto();
}

__attribute__((visibility("default"))) void empty_state_hide(void) {
    if (mu.pronto && vuoto && vuoto == *mu.ui_screen && *mu.current_wall) mu.metti_figura(*mu.ui_img_wall, mu.current_wall);
    vuoto = NULL;
    if (mu.togli_vuoto) mu.togli_vuoto();
}

__attribute__((visibility("default"))) void load_wallpaper(
    elemento_t *schermo, gruppo_t *gruppo, elemento_t *immagine, const int tipo
) {
    if (!mu.carica_sfondo) return;
    mu.carica_sfondo(schermo, gruppo, immagine, tipo);
    if (mu.pronto) sfondo_vuoto();
}

__attribute__((visibility("default"))) elemento_t *build_message_panel(
    const void *tema, const void *console, elemento_t **scritta
) {
    if (!mu.fai_messaggio) return NULL;
    elemento_t *fascia = mu.fai_messaggio(tema, console, scritta);
    const elemento_t *elenco = mu.pronto ? *mu.ui_pnl_content : NULL;
    char cartella[1024];
    if (!fascia || !elenco || !mu.mux_exists(elenco) || !*mu.theme_base) return fascia;
    const int scritti = snprintf(cartella, sizeof(cartella), "%s/%simage/scorrimento", *mu.theme_base, mu.mux_dim);
    if (scritti < 0 || (size_t) scritti >= sizeof(cartella) || access(cartella, X_OK) != 0) return fascia;

    const int32_t margine = mu.mux_get_look(elenco, 0, MARGINE_SINISTRO).numero - FILO;
    const int32_t fondo = mu.mux_get_look(elenco, 0, Y).numero + mu.mux_get_look(elenco, 0, ALTEZZA).numero + FILO;
    /* Con più messaggi insieme muOS riscrive la Y di ognuno, contata dal basso: lo spostamento resta. */
    const int32_t suo_fondo = mu.mux_screen_height() + mu.mux_get_look(fascia, 0, Y).numero;
    mu.mux_set_look(fascia, LARGHEZZA, (valore_t) {.numero = mu.mux_screen_width() - 2 * margine}, 0);
    mu.mux_set_look(fascia, SPOSTA_Y, (valore_t) {.numero = fondo - suo_fondo}, 0);
    return fascia;
}

__attribute__((visibility("default"))) void mascot_follow(elemento_t *schermo, elemento_t *cella) {
    if (!mu.segui) return;
    if (mu.pronto && cella && l.cornice && mu.mux_exists(l.cornice) && mu.mux_get_parent(l.cornice) == schermo
        && l.griglia == *mu.ui_pnl_grid && mu.mux_get_parent(cella) == l.griglia) {
        sposta_cornice(cella);
        return;
    }
    mu.segui(schermo, cella);
    if (mu.pronto) accendi_cornice(schermo, cella);
}

__attribute__((visibility("default"))) void mascot_remove(void) {
    if (mu.pronto) spegni_cornice();
    if (mu.via_mascotte) mu.via_mascotte();
}

__attribute__((visibility("default"))) void nav_watch_list_overflow(elemento_t *pannello) {
    if (!mu.guarda_lista) return;
    if (!mu.pronto) {
        mu.guarda_lista(pannello);
        return;
    }
    if (s.pannello) {
        ferma_lista();
        via_fantasmi();
    }
    if (strcmp(mu.mux_module, "muxspace") == 0)
        mu.mux_set_look(pannello, MARGINE_DESTRO, mu.mux_get_look(pannello, 0, MARGINE_SINISTRO), 0);
    /* Prima di quello di muOS: quando ridisegna la riga sollevata, le righe sono di nuovo al loro posto. */
    mu.mux_listen(pannello, SEGNALE_DISEGNO, al_disegno, NULL);
    mu.mux_listen(pannello, SEGNALE_DISEGNO_DOPO, dopo_il_disegno, NULL);
    mu.mux_listen(pannello, SEGNALE_TOLTO, pannello_tolto, NULL);
    mu.guarda_lista(pannello);
    s.pannello = pannello;
    s.riga = NULL;
}

__attribute__((visibility("default"))) void nav_focus_shake_cb(const gruppo_t *gruppo) {
    if (mu.pronto && s.pannello && !*mu.grid_mode_enabled) {
        const elemento_t *riga = mu.mux_get_focused(gruppo);
        if (riga && mu.mux_get_parent(riga) == s.pannello) {
            mu.mux_repaint(s.pannello);
            return;
        }
    }
    if (mu.scossa) mu.scossa(gruppo);
}

__attribute__((visibility("default"))) void nav_suppress_next_shake(void) {
    s.dritto = true;
    if (mu.niente_scossa) mu.niente_scossa();
}

__attribute__((visibility("default"))) void list_win_step(const void *vista, const int passi, const int verso) {
    if (passi) f.verso = verso > 0 ? 1 : -1;
    if (mu.muovi_lista) mu.muovi_lista(vista, passi, verso);
}

__attribute__((visibility("default"))) void mux_image_set(elemento_t *e, const void *fonte) {
    if (!mu.metti_figura) return;
    mu.metti_figura(e, fonte);
    if (!mu.pronto || !e || e != f.immagine) return;
    f.cambiata = true;
    /* Svuotata senza che ne stia arrivando un'altra: la voce non ha figura. */
    if (vuota(fonte) && !f.caricando) f.in_arrivo = false;
}

/* La struttura di muOS comincia con il percorso ed è più grande di due registri: arriva come puntatore. */
__attribute__((visibility("default"))) void update_image(elemento_t *e, const char *const *figura_nuova) {
    if (!mu.carica_figura) return;
    f.caricando = e && e == f.immagine;
    mu.carica_figura(e, figura_nuova);
    if (f.caricando) f.in_arrivo = *figura_nuova && access(*figura_nuova, R_OK) == 0;
    f.caricando = false;
}

/* ---- avvio ---- */

static bool stesso_build_id(const struct dl_phdr_info *info, const char *atteso) {
    for (int i = 0; i < info->dlpi_phnum; i++) {
        const ElfW(Phdr) *parte = &info->dlpi_phdr[i];
        if (parte->p_type != PT_NOTE) continue;
        const char *nota = (const char *) (info->dlpi_addr + parte->p_vaddr), *fine = nota + parte->p_memsz;
        while (nota + sizeof(ElfW(Nhdr)) <= fine) {
            const ElfW(Nhdr) *testa = (const ElfW(Nhdr) *) nota;
            const char *nome = nota + sizeof(*testa);
            const uint8_t *dati = (const uint8_t *) nome + ((testa->n_namesz + 3u) & ~3u);
            if (testa->n_type == NT_GNU_BUILD_ID && testa->n_namesz == 4 && memcmp(nome, "GNU", 4) == 0) {
                char scritto[2 * 64 + 1] = "";
                for (uint32_t k = 0; k < testa->n_descsz && k < 64; k++)
                    snprintf(scritto + 2 * k, 3, "%02x", dati[k]);
                return strcmp(scritto, atteso) == 0;
            }
            nota = (const char *) dati + ((testa->n_descsz + 3u) & ~3u);
        }
    }
    return false;
}

static int riconosci(struct dl_phdr_info *info, const size_t misura, void *dati) {
    (void) misura;
    const char *nome = strrchr(info->dlpi_name, '/');
    nome = nome ? nome + 1 : info->dlpi_name;
    for (size_t i = 0; i < sizeof(impronte) / sizeof(*impronte); i++)
        if (strcmp(nome, impronte[i].nome) == 0) *(int *) dati += stesso_build_id(info, impronte[i].build_id);
    return 0;
}

static bool cerca_tutto(void) {
#define F(torna, nome, argomenti)                                                                                      \
    if (!(mu.nome = (torna(*) argomenti) dlsym(RTLD_DEFAULT, #nome))) return false;
    FUNZIONI(F)
#undef F
#define D(tipo, nome)                                                                                                  \
    if (!(mu.nome = (tipo *) dlsym(RTLD_DEFAULT, #nome))) return false;
    DATI(D)
#undef D
    mu.mux_text_kind = dlsym(RTLD_DEFAULT, "mux_text_kind");
    mu.mux_image_kind = dlsym(RTLD_DEFAULT, "mux_image_kind");
    return mu.mux_text_kind && mu.mux_image_kind && mu.guarda_lista && mu.scossa && mu.niente_scossa && mu.segui
           && mu.via_mascotte && mu.metti_figura && mu.carica_figura && mu.muovi_lista && mu.carica_sfondo
           && mu.mostra_vuoto && mu.togli_vuoto && mu.fai_messaggio;
}

__attribute__((constructor)) static void avvio(void) {
    /* I programmi lanciati dal menu non devono ereditarla. */
    unsetenv("LD_PRELOAD");
    mu.guarda_lista = (void (*)(elemento_t *)) dlsym(RTLD_NEXT, "nav_watch_list_overflow");
    mu.scossa = (void (*)(const gruppo_t *)) dlsym(RTLD_NEXT, "nav_focus_shake_cb");
    mu.niente_scossa = (void (*)(void)) dlsym(RTLD_NEXT, "nav_suppress_next_shake");
    mu.segui = (void (*)(elemento_t *, elemento_t *)) dlsym(RTLD_NEXT, "mascot_follow");
    mu.via_mascotte = (void (*)(void)) dlsym(RTLD_NEXT, "mascot_remove");
    mu.metti_figura = (void (*)(elemento_t *, const void *)) dlsym(RTLD_NEXT, "mux_image_set");
    mu.carica_figura = (void (*)(elemento_t *, const char *const *)) dlsym(RTLD_NEXT, "update_image");
    mu.muovi_lista = (void (*)(const void *, int, int)) dlsym(RTLD_NEXT, "list_win_step");
    mu.carica_sfondo = (void (*)(elemento_t *, gruppo_t *, elemento_t *, int)) dlsym(RTLD_NEXT, "load_wallpaper");
    mu.mostra_vuoto = (void (*)(const char *, const char *)) dlsym(RTLD_NEXT, "empty_state_show");
    mu.togli_vuoto = (void (*)(void)) dlsym(RTLD_NEXT, "empty_state_hide");
    mu.fai_messaggio =
        (elemento_t * (*) (const void *, const void *, elemento_t **)) dlsym(RTLD_NEXT, "build_message_panel");
    if (!mu.guarda_lista) return; /* non è il menu */

    int riconosciute = 0;
    dl_iterate_phdr(riconosci, &riconosciute);
    mu.pronto = riconosciute == (int) (sizeof(impronte) / sizeof(*impronte)) && cerca_tutto();
    if (!mu.pronto) fprintf(stderr, "scorrimento: muOS diverso da quello per cui è fatta, resto ferma\n");
}
