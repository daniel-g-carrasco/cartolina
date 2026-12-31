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
 * sfondo per la sola lista. Un tema può avere due sfondi, image/wall/<schermata>.png per l'elenco vuoto e
 * image/wall/<schermata>/default.png per quello con le voci, ma in Collection e History muOS sceglie prima di leggere le
 * voci e poi non cambia più: qui si mette sempre quello giusto, con i temi che hanno image/scorrimento.
 *
 * Foto dei salvataggi: in History e Collection muOS può mostrare quella dell'ultimo salvataggio al posto della copertina. È la cattura di
 * tutto lo schermo, bande nere comprese, e la riduce al 42 % in un angolo. Con un tema che ha image/scorrimento/salvataggio.png, la scheda
 * delle console senza figura e senza scritte, la foto senza bande riempie il posto della figura, tagliata ai bordi, e sotto ci sono la data
 * del salvataggio e il tempo di gioco contato da muOS, con le scritte di image/scorrimento/salvataggio-scritte.png.
 *
 * Activity Tracker: muOS scrive «[23h 32m] Titolo» su tutta la larghezza e mette la copertina sopra l'elenco. Con un tema che ha
 * image/scorrimento/tempi.png il tempo va in fondo alla riga, in breve («23h»), e a destra c'è la scheda della foto dell'ultimo salvataggio, con
 * il tempo di gioco e quante volte lo si è avviato. Nei dettagli di un gioco la scheda resta, ogni nome prende il posto che gli serve e le date sono
 * come quelle delle schede; il riepilogo di tutti i giochi, che ha nomi lunghi, resta a tutta larghezza e senza copertina.
 *
 * Screenshots: muOS mette la foto sbiadita sotto l'elenco. Con lo stesso tema va nella scheda a destra, e con A si apre intera come sempre.
 *
 * Themes, Theme Downloader e Boot Logo: l'anteprima, che muOS appoggia in basso a destra, sta in mezzo al suo riquadro.
 *
 * Nomi delle cartelle: muOS cerca la figura di una console con il nome preciso della cartella. Con un tema che ha
 * image/scorrimento/cartelle.tsv si riconoscono anche «Nintendo_64», «super-famicom», «03. GBA roms» o «Megadirve».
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
#include <ctype.h>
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
#include <sys/stat.h>
#include <time.h>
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

#define FOTO_TENUTE 8 /* schede dei salvataggi già fatte, 400 kB l'una */
#ifndef DOVE_FOTO
#define DOVE_FOTO "/tmp" /* in memoria */
#endif
#define NOME_FOTO "scorrimento-foto-"
#define SOTTILE 4    /* i fili della tabella e gli angoli smussati non si muovono: prendono subito i colori nuovi */
#define ALTA_SCRITTA 60 /* i pezzi più bassi sono scritte: scorrono intere, non solo le lettere diverse */


#define TRA_NOME_E_DATO 12 /* punti, al meno */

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
    const char *percorso;
    int16_t ancora, larga, alta, margini[4]; /* larga e alta: quanto può essere al più; 0, alla sua misura */
} richiesta_t; /* struct image_settings */
_Static_assert(sizeof(richiesta_t) == 24, "struct image_settings");

typedef struct {
    size_t secondi, partite;
    long ultima;
} attivita_t; /* activity_summary */

typedef struct {
    uint32_t formato, larga, alta;
} misure_t; /* mux_image_info_t */

typedef struct {
    uint64_t opaco[16];
} aspetto_t; /* mux_box_look_t: 80 byte, qui con margine */

enum { SCELTO = 1 << 1 };
enum { SEGNALE_DISEGNO = 9, SEGNALE_DISEGNO_DOPO = 10, SEGNALE_TOLTO = 11 };
enum { TESTO_PUNTINI = 1 };
enum {
    LARGHEZZA = 1, LARGHEZZA_MASSIMA = 3, ALTEZZA = 4, X = 5, Y = 6, DISPOSIZIONE = 8, MARGINE_SINISTRO = 11, MARGINE_DESTRO = 12,
    SPOSTA_X = 16, SPOSTA_Y = 17, CRESCITA = 22, TINTA = 63, TINTA_PIENA = 64, TRASPARENZA = 65, MOTO = 71
};
#define QUANTO_SERVE 0x20003000 /* MUX_HUG */
#define NASCOSTO 1u             /* MUX_HIDDEN */
#define A_DESTRA 8              /* MUX_AT_RIGHT */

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
    F(bool, mux_image_probe, (const void *, misure_t *))                                                               \
    F(void, mux_clear_trait, (elemento_t *, uint32_t))                                                                 \
    F(void, clear_box_image, (void))                                                                                   \
    F(rettangolo_t, layout_content, (const elemento_t *))                                                              \
    F(punti_t *, mux_bitmap_new, (int32_t, int32_t, uint32_t))                                                         \
    F(void, mux_bitmap_free, (punti_t *))                                                                              \
    F(uint32_t, activity_key_hash, (const char *))                                                                     \
    F(int, activity_summary_read, (uint32_t, attivita_t *))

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
    void (*carica_figura)(elemento_t *, const richiesta_t *);
    int (*trova_foto)(const char *, int, char *, size_t);
    void (*mostra_foto)(const char *, elemento_t **, int *);
    void (*mostra_copertina)(const char *, char *, char *, elemento_t **, int *);
    char *(*cartella_di)(const char *);
    void (*dividi_riga)(const elemento_t *, const elemento_t *, elemento_t *);
    void (*metti_in_ordine)(elemento_t *, int);
    int (*cerca_figura)(const char *, const char *, const char *, const char *, const char *, const char *, char *, size_t);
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
static bool trova_accanto(const char *immagine, const char *cartella, char *dove, const size_t misura) {
    const char *qui = immagine && *immagine == '/' ? strstr(immagine, cartella) : NULL;
    if (!qui) return false;
    const char *schermata = qui + strlen(cartella), *fine = strpbrk(schermata, "/.");
    if (!fine || *fine != '/') return false;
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
    if (!mu.mux_is_kind(mascotte, mu.mux_image_kind) || !trova_accanto(mu.mux_image_get(mascotte), "/image/menu/", accese, sizeof(accese)))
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

/* I temi pensati per questa libreria hanno image/scorrimento: gli altri restano come li mostra muOS. */
static bool tema_adatto(const int lunga, const char *radice) {
    char cartella[1024];
    const int scritti = snprintf(cartella, sizeof(cartella), "%.*s/image/scorrimento", lunga, radice);
    return scritti > 0 && (size_t) scritti < sizeof(cartella) && access(cartella, X_OK) == 0;
}

enum { VOCI_DI_SEARCH = 3 }; /* Lookup, Local, Global: i giochi trovati vengono dopo */

/* Lo sfondo per ciò che si vede ora, tra quelli che il tema ha per la schermata: `/vuoto` senza voci, `/default` con le voci, `/lookup` sulle voci di
 * Search che non sono giochi, dove muOS toglie la copertina. Se manca resta quello di sempre. current_wall, scelto da muOS, non si tocca. */
static void scegli_sfondo(void) {
    static const char cartella[] = "/image/wall/";
    const char *qui = strstr(mu.current_wall, cartella);
    if (!qui) return;
    const char *schermata = qui + strlen(cartella), *fine = strpbrk(schermata, "/.");
    if (!fine || (strcmp(fine, ".png") != 0 && strcmp(fine, "/default.png") != 0)) return;
    if (!tema_adatto((int) (qui - mu.current_wall), mu.current_wall)) return;
    const char *adatto = vuoto && vuoto == *mu.ui_screen             ? "/vuoto"
                         : strncmp(schermata, "muxsearch.", 10) != 0 ? "/default"
                         : *mu.current_item_index < VOCI_DI_SEARCH   ? "/lookup"
                                                                     : "";
    char giusto[1024];
    for (;; adatto = "") {
        const int scritti = snprintf(giusto, sizeof(giusto), "%.*s%s.png", (int) (fine - mu.current_wall), mu.current_wall, adatto);
        if (scritti > 0 && (size_t) scritti < sizeof(giusto) && access(giusto, R_OK) == 0) break;
        if (!*adatto) return;
    }
    const char *ora = mu.mux_image_get(*mu.ui_img_wall); /* muOS ripassa di qui a ogni spostamento: si cambia solo se serve */
    if (!ora || strcmp(ora, giusto) != 0) mu.metti_figura(*mu.ui_img_wall, giusto);
}

/* ---- schede con una foto: salvataggi, Activity Tracker, Screenshots ---- */

enum { SALVATAGGIO, ATTIVITA, SCATTO };

static struct {
    char foto[1024], scheda[64];
    int tipo;
    struct timespec quando;
} tenute[FOTO_TENUTE]; /* le ultime: si va avanti e indietro senza rifarle */
static unsigned foto_fatte;

static uint32_t punto(const lettura_t *l, const int x, const int y) {
    return ((const uint32_t *) l->dati)[y * (int) l->larga + x];
}

/* Quante righe (o colonne) nere ha la foto, uguali dalle due parti. */
static int bande(const lettura_t *l, const bool righe) {
    const int quante = (int) (righe ? l->alta : l->larga), lunga = (int) (righe ? l->larga : l->alta);
    for (int i = 0; i < quante / 2; i++)
        for (int k = 0; k < lunga; k++)
            if ((righe ? punto(l, k, i) | punto(l, k, quante - 1 - i) : punto(l, i, k) | punto(l, quante - 1 - i, k)) & 0xffffff)
                return i;
    return quante / 2;
}

/* Il gioco dentro la cattura. Una schermata nera con un logo in mezzo non è una banda larga: ciò che resta deve occupare quasi tutta una delle
 * due misure e avere le proporzioni di un gioco; altrimenti si tolgono al più le bande di un 4:3. */
static rettangolo_t senza_bande(const lettura_t *l) {
    const int larga = (int) l->larga, alta = (int) l->alta;
    int lati = bande(l, false), sopra = bande(l, true);
    const int w = larga - 2 * lati, h = alta - 2 * sopra;
    if ((w * 100 < larga * 88 && h * 100 < alta * 88) || w * 9 > h * 16 || w * 5 < h * 3) {
        const int lati_43 = larga * 3 > alta * 4 ? (larga - alta * 4 / 3) / 2 : 0, sopra_43 = larga * 3 < alta * 4 ? (alta - larga * 3 / 4) / 2 : 0;
        lati = lati < lati_43 ? 0 : lati_43;
        sopra = sopra < sopra_43 ? 0 : sopra_43;
    }
    return (rettangolo_t) {lati, sopra, larga - lati - 1, alta - sopra - 1};
}

/* Una zona della foto, in 256esimi di punto, portata a `w` × `h`: media dei punti coperti, anche in parte. Così rimpicciolisce senza trama e
 * ingrandisce senza sfocare. Prima in larghezza, una riga della foto per volta, poi in altezza: sulla console un quarto del tempo. */
static bool riduci(const lettura_t *foto, const rettangolo_t zona, const int w, const int h, uint32_t *punti) {
    const int32_t passo_w = zona.destra - zona.sinistra, passo_h = zona.basso - zona.alto;
    const int prima = zona.alto >> 8, righe = ((zona.basso + 255) >> 8) - prima;
    uint16_t *strette = malloc((size_t) righe * (size_t) w * 3 * sizeof(*strette)); /* ogni canale in 256esimi */
    uint32_t *somme = malloc((size_t) w * 3 * sizeof(*somme));
    if (!strette || !somme) {
        free(strette);
        free(somme);
        return false;
    }
    for (int x = 0; x < w; x++) {
        const int32_t da = zona.sinistra + (int32_t) ((int64_t) x * passo_w / w), a = zona.sinistra + (int32_t) ((int64_t) (x + 1) * passo_w / w);
        for (int r = 0; r < righe; r++) {
            uint32_t rosso = 0, verde = 0, blu = 0;
            for (int32_t q = da >> 8; q << 8 < a; q++) {
                const uint32_t suo = (uint32_t) ((a < (q + 1) << 8 ? a : (q + 1) << 8) - (da > q << 8 ? da : q << 8)), c = punto(foto, q, prima + r);
                rosso += suo * (c >> 16 & 255), verde += suo * (c >> 8 & 255), blu += suo * (c & 255);
            }
            uint16_t *qui = &strette[(r * w + x) * 3];
            const uint32_t largo = (uint32_t) (a - da);
            qui[0] = (uint16_t) (rosso * 256 / largo), qui[1] = (uint16_t) (verde * 256 / largo), qui[2] = (uint16_t) (blu * 256 / largo);
        }
    }
    for (int y = 0; y < h; y++) {
        const int32_t da = zona.alto + (int32_t) ((int64_t) y * passo_h / h), a = zona.alto + (int32_t) ((int64_t) (y + 1) * passo_h / h);
        memset(somme, 0, (size_t) w * 3 * sizeof(*somme));
        for (int32_t q = da >> 8; q << 8 < a; q++) {
            const uint32_t suo = (uint32_t) ((a < (q + 1) << 8 ? a : (q + 1) << 8) - (da > q << 8 ? da : q << 8));
            const uint16_t *riga = &strette[(q - prima) * w * 3];
            for (int i = 0; i < w * 3; i++) somme[i] += suo * riga[i];
        }
        const uint32_t alto = (uint32_t) (a - da) * 256;
        for (int x = 0; x < w; x++)
            punti[y * w + x] = 0xff000000 | (somme[x * 3] + alto / 2) / alto << 16 | (somme[x * 3 + 1] + alto / 2) / alto << 8 | (somme[x * 3 + 2] + alto / 2) / alto;
    }
    free(strette);
    free(somme);
    return true;
}

/* Le scritte del tema, una accanto all'altra e grandi il doppio, nell'ordine di `catalogo.py`. */
enum { SALVATO, GIOCATO, AVVII, SCATTATO, GRANDE, CIFRE, DUE_PUNTI = CIFRE + 10, VIRGOLA, SPAZIO, ORE, MINUTI, NIENTE, PER, MESI, SCRITTE = MESI + 12 };
enum { ORE_BREVI = 10, MINUTI_BREVI, SCRITTE_BREVI }; /* image/scorrimento/tempi.png: le dieci cifre, «h», «m» */

typedef struct {
    int quante, quali[24];
} frase_t;

static void aggiungi(frase_t *frase, const int quale) {
    if (frase->quante < (int) (sizeof(frase->quali) / sizeof(*frase->quali))) frase->quali[frase->quante++] = quale;
}

static void aggiungi_numero(frase_t *frase, const unsigned long numero, const int cifre) {
    char scritto[24];
    snprintf(scritto, sizeof(scritto), "%0*lu", cifre, numero);
    for (const char *c = scritto; *c; c++) aggiungi(frase, CIFRE + *c - '0');
}

/* «31 Dec, 01:30»; di un altro anno, «31 Dec 2025». */
static frase_t scrivi_data(const time_t quando, const time_t adesso) {
    frase_t frase = {0};
    struct tm data, oggi;
    if (!localtime_r(&quando, &data) || !localtime_r(&adesso, &oggi)) return frase;
    aggiungi_numero(&frase, (unsigned long) data.tm_mday, 1);
    aggiungi(&frase, SPAZIO);
    aggiungi(&frase, MESI + data.tm_mon);
    if (data.tm_year != oggi.tm_year) {
        aggiungi(&frase, SPAZIO);
        aggiungi_numero(&frase, (unsigned long) data.tm_year + 1900, 1);
        return frase;
    }
    aggiungi(&frase, VIRGOLA);
    aggiungi(&frase, SPAZIO);
    aggiungi_numero(&frase, (unsigned long) data.tm_hour, 2);
    aggiungi(&frase, DUE_PUNTI);
    aggiungi_numero(&frase, (unsigned long) data.tm_min, 2);
    return frase;
}

/* «2 h 14 min», «47 min»; un trattino se muOS non l'ha contato. */
static frase_t scrivi_durata(const size_t secondi) {
    frase_t frase = {0};
    const size_t minuti = secondi && secondi < 60 ? 1 : secondi / 60;
    if (!minuti) {
        aggiungi(&frase, NIENTE);
        return frase;
    }
    if (minuti >= 60) {
        aggiungi_numero(&frase, minuti / 60, 1);
        aggiungi(&frase, ORE);
        if (minuti % 60) aggiungi(&frase, SPAZIO);
    }
    if (minuti % 60) {
        aggiungi_numero(&frase, minuti % 60, 1);
        aggiungi(&frase, MINUTI);
    }
    return frase;
}

/* Il colore `sopra`, con la sua trasparenza, sul punto `sotto`, pieno o vuoto. */
static uint32_t sovrapponi(const uint32_t sotto, const uint32_t sopra) {
    const uint32_t a = sopra >> 24;
    uint32_t c = 0xff000000;
    if (!(sotto >> 24)) return sopra;
    for (int i = 0; i < 24; i += 8) c |= ((sotto >> i & 255) * (255 - a) + (sopra >> i & 255) * a + 127) / 255 << i;
    return c;
}

/* Dove comincia e dove finisce ogni scritta, dalla prima fila di punti. */
static bool leggi_segni(const lettura_t *scritte, int *segni, const int quante) {
    int quanti = 0;
    for (int x = 0; x < (int) scritte->larga; x++)
        if (punto(scritte, x, 0) >> 24) {
            if (quanti < 2 * quante) segni[quanti] = x;
            quanti++;
        }
    return quanti == 2 * quante;
}

static int lunga_frase(const frase_t *frase, const int *segni) {
    int lunga = 0;
    for (int i = 0; i < frase->quante; i++) lunga += segni[2 * frase->quali[i] + 1] - segni[2 * frase->quali[i]];
    return lunga;
}

/* Una frase nella riga che comincia a `y`: da sinistra, o fino a `x` se `in_fondo`. Le misure delle scritte sono in mezzi punti. */
static void scrivi_frase(
    uint32_t *scheda, const int larga, const int y, int x, const bool in_fondo, const frase_t *frase, const lettura_t *scritte, const int *segni
) {
    if (in_fondo) x -= lunga_frase(frase, segni);
    for (int i = 0; i < frase->quante; i++) {
        const int da = segni[2 * frase->quali[i]], a = segni[2 * frase->quali[i] + 1];
        for (int px = x / 2; px <= (x + a - da) / 2; px++)
            for (int py = 1; py < (int) scritte->alta / 2; py++) { /* nella prima fila ci sono i segni */
                uint32_t pieno = 0, colore = 0;
                for (int k = 0; k < 4; k++) {
                    const int qui = da + 2 * px + k % 2 - x;
                    if (qui < da || qui >= a) continue;
                    const uint32_t c = punto(scritte, qui, 2 * py + k / 2);
                    pieno += c >> 24;
                    if (c >> 24 >= colore >> 24) colore = c;
                }
                if (!pieno || px < 0 || px >= larga) continue;
                uint32_t *qui = &scheda[(y + py) * larga + px];
                *qui = sovrapponi(*qui, (colore & 0xffffff) | (pieno + 2) / 4 << 24);
            }
        x += a - da;
    }
}

/* Quanto è grosso il contorno di una scheda; accanto può restare un velo. */
static int filo_di(const lettura_t *scheda) {
    int filo = 0;
    while (filo < (int) scheda->larga / 2 && punto(scheda, filo, (int) scheda->alta / 3) >> 31) filo++;
    return filo;
}

/* La scheda del tema con la foto dove è trasparente, grande abbastanza da non lasciare vuoti e tagliata in parti uguali, e due righe di nome e dato. */
static uint32_t *componi(const lettura_t *foto, const lettura_t *vuota_del_tema, const lettura_t *scritte, const frase_t righe[2][2]) {
    const int larga = (int) vuota_del_tema->larga, alta = (int) vuota_del_tema->alta, riga = (int) scritte->alta / 2;
    const int filo = filo_di(vuota_del_tema);
    int segni[2 * SCRITTE], fine;
    for (fine = alta / 3; fine < alta && punto(vuota_del_tema, larga / 2, fine) >> 24 != 255;) fine++;
    const int w = larga - 2 * filo, h = fine - filo, dati = alta - filo - 2 * riga;
    if (!leggi_segni(scritte, segni, SCRITTE) || w <= 0 || h <= 0 || dati < alta / 3 || dati + 2 * riga > alta) return NULL;
    rettangolo_t gioco = senza_bande(foto); /* da qui in 256esimi di punto, con gli ultimi due bordi esclusi */
    gioco = (rettangolo_t) {gioco.sinistra * 256, gioco.alto * 256, (gioco.destra + 1) * 256, (gioco.basso + 1) * 256};
    const int64_t gw = gioco.destra - gioco.sinistra, gh = gioco.basso - gioco.alto;
    if (gw * h > gh * w) {
        const int32_t taglio = (int32_t) ((gw - gh * w / h) / 2);
        gioco.sinistra += taglio, gioco.destra -= taglio;
    } else {
        const int32_t taglio = (int32_t) ((gh - gw * h / w) / 2);
        gioco.alto += taglio, gioco.basso -= taglio;
    }
    uint32_t *scheda = malloc((size_t) larga * (size_t) alta * sizeof(*scheda)), *figura = malloc((size_t) w * (size_t) h * sizeof(*figura));
    if (!scheda || !figura || !riduci(foto, gioco, w, h, figura)) {
        free(scheda);
        free(figura);
        return NULL;
    }
    for (int y = 0; y < alta; y++)
        for (int x = 0; x < larga; x++) {
            const uint32_t suo = punto(vuota_del_tema, x, y);
            const int fx = x - filo, fy = y - filo;
            const bool dentro = suo >> 24 != 255 && fx >= 0 && fx < w && fy >= 0 && fy < h;
            scheda[y * larga + x] = !dentro ? suo : suo >> 24 ? sovrapponi(figura[fy * w + fx], suo) : figura[fy * w + fx];
        }
    free(figura);
    for (int i = 0; i < 2; i++) {
        scrivi_frase(scheda, larga, dati + i * riga, 2 * filo + segni[0], false, &righe[i][0], scritte, segni);
        scrivi_frase(scheda, larga, dati + i * riga, 2 * (larga - filo) - segni[0], true, &righe[i][1], scritte, segni);
    }
    return scheda;
}

static bool scrivi_bmp(const char *dove, const uint32_t *punti, const uint32_t larga, const uint32_t alta) {
    const uint32_t testa = 14 + 108, peso = larga * alta * 4;
    const uint32_t campi[] = {testa + peso, 0, testa, 108, larga, -alta, 1 | 32 << 16, 3, peso, 0, 0, 0, 0, 0xff0000, 0xff00, 0xff, 0xff000000};
    uint8_t inizio[14 + 108] = {'B', 'M'}; /* BITMAPV4HEADER: 32 bit con la trasparenza, dall'alto in basso */
    memcpy(inizio + 2, campi, sizeof(campi));
    FILE *file = fopen(dove, "wb");
    if (!file) return false;
    const bool bene = fwrite(inizio, sizeof(inizio), 1, file) == 1 && fwrite(punti, peso, 1, file) == 1;
    return (fclose(file) == 0) & bene;
}

/* Quelle di un menu chiuso, per esempio per avviare un gioco. */
static bool foto_buttate;
static void butta_foto_vecchie(void) {
    if (foto_buttate) return;
    foto_buttate = true;
    DIR *cartella = opendir(DOVE_FOTO);
    char quale[sizeof(DOVE_FOTO) + 256];
    for (const struct dirent *voce; cartella && (voce = readdir(cartella));) {
        if (strncmp(voce->d_name, NOME_FOTO, strlen(NOME_FOTO)) != 0) continue;
        snprintf(quale, sizeof(quale), "%s/%s", DOVE_FOTO, voce->d_name);
        unlink(quale);
    }
    if (cartella) closedir(cartella);
}

static struct {
    char foto[1024];
    uint32_t gioco;
    int tipo;
} salvata; /* l'ultima che muOS ha trovato, di quale gioco è e per quale schermata */

static bool nel_tema(char *dove, const size_t lunga, const char *nome) {
    const int scritti = *mu.theme_base ? snprintf(dove, lunga, "%s/%s/image/scorrimento/%s.png", *mu.theme_base, mu.mux_dim, nome) : 0;
    return scritti > 0 && (size_t) scritti < lunga && access(dove, R_OK) == 0;
}

static bool apri_del_tema(lettura_t *letta, const char *nome) {
    char dove[1024];
    return nel_tema(dove, sizeof(dove), nome) && mu.mux_image_open(letta, dove);
}

/* La cornice degli elenchi, che sta negli sfondi del tema tutta fuori dalle righe, è grossa quanto il contorno delle schede. */
static int32_t filo_del_tema(void) {
    static char ultimo[1024];
    static int32_t filo;
    char dove[1024];
    lettura_t scheda;
    if (!nel_tema(dove, sizeof(dove), "salvataggio")) return 3;
    if (strcmp(dove, ultimo) != 0 && mu.mux_image_open(&scheda, dove)) {
        filo = scheda.dati ? filo_di(&scheda) : 3;
        strcpy(ultimo, dove);
        mu.mux_image_close(&scheda);
    }
    return *ultimo ? filo : 3;
}

static void scrivi_righe(frase_t righe[2][2], const lettura_t *foto, const time_t scattata) {
    attivita_t attivita = {0};
    if (salvata.tipo != SCATTO && !mu.activity_summary_read(salvata.gioco, &attivita)) attivita = (attivita_t) {0};
    memset(righe, 0, 4 * sizeof(frase_t));
    const int prima = salvata.tipo == ATTIVITA ? 0 : 1; /* il tempo di gioco sta sotto la data, o sopra gli avvii */
    if (salvata.tipo == SCATTO) {
        aggiungi(&righe[1][0], GRANDE);
        aggiungi_numero(&righe[1][1], foto->larga, 1);
        aggiungi(&righe[1][1], PER);
        aggiungi_numero(&righe[1][1], foto->alta, 1);
    } else {
        aggiungi(&righe[prima][0], GIOCATO);
        righe[prima][1] = scrivi_durata(attivita.secondi);
    }
    if (salvata.tipo == ATTIVITA) {
        aggiungi(&righe[1][0], AVVII);
        aggiungi_numero(&righe[1][1], attivita.partite, 1);
    } else {
        aggiungi(&righe[0][0], salvata.tipo == SCATTO ? SCATTATO : SALVATO);
        righe[0][1] = scrivi_data(scattata, time(NULL));
    }
}

/* Il file con la scheda fatta da una foto; NULL se la figura è un'altra cosa, o se il tema non ha la sua scheda. */
static const char *scheda_di(const char *foto) {
    struct stat stato;
    if (!foto || !*salvata.foto || strcmp(foto, salvata.foto) != 0 || !*mu.theme_base || stat(foto, &stato) != 0) return NULL;
    for (int i = 0; i < FOTO_TENUTE; i++)
        if (tenute[i].tipo == salvata.tipo && strcmp(tenute[i].foto, foto) == 0 && memcmp(&tenute[i].quando, &stato.st_mtim, sizeof(stato.st_mtim)) == 0)
            return tenute[i].scheda;

    lettura_t vuota_del_tema, scritte, letta;
    if (!apri_del_tema(&vuota_del_tema, "salvataggio")) return NULL;
    uint32_t *punti = NULL;
    const uint32_t larga = vuota_del_tema.larga, alta = vuota_del_tema.alta;
    if (apri_del_tema(&scritte, "salvataggio-scritte")) {
        if (mu.mux_image_open(&letta, foto)) {
            frase_t righe[2][2];
            scrivi_righe(righe, &letta, stato.st_mtim.tv_sec);
            if (vuota_del_tema.dati && scritte.dati && letta.dati) punti = componi(&letta, &vuota_del_tema, &scritte, righe);
            mu.mux_image_close(&letta);
        }
        mu.mux_image_close(&scritte);
    }
    mu.mux_image_close(&vuota_del_tema);
    if (!punti) return NULL;

    butta_foto_vecchie();
    const int posto = (int) (foto_fatte % FOTO_TENUTE);
    if (*tenute[posto].scheda) {
        mu.mux_image_forget(tenute[posto].scheda);
        unlink(tenute[posto].scheda);
    }
    /* Un nome nuovo ogni volta: muOS riconosce le figure già lette da nome, misura e secondo di scrittura. */
    snprintf(tenute[posto].scheda, sizeof(tenute[posto].scheda), "%s/%s%u.bmp", DOVE_FOTO, NOME_FOTO, foto_fatte++);
    const bool scritta = scrivi_bmp(tenute[posto].scheda, punti, larga, alta);
    free(punti);
    snprintf(tenute[posto].foto, sizeof(tenute[posto].foto), "%s", scritta ? foto : "");
    tenute[posto].quando = stato.st_mtim;
    tenute[posto].tipo = salvata.tipo;
    traccia("foto", posto, scritta);
    return scritta ? tenute[posto].scheda : NULL;
}

/* ---- le altre schermate a due schede ---- */

/* Solo con un tema fatto per queste: quelli di prima non hanno tempi.png. */
static bool siamo_in(const char *schermata) {
    char dove[1024];
    return strcmp(mu.mux_module, schermata) == 0 && nel_tema(dove, sizeof(dove), "tempi");
}

static char gioco_scelto[1024]; /* nell'Activity Tracker */

/* «[1d 3h 32m]», «[47m]», o «[14]» quando muOS mostra gli avvii, in breve: «27h», «47m», «14». Torna dove comincia il titolo. */
static const char *in_breve(const char *scritto, char *breve, const size_t lunga) {
    unsigned long numero, ore = 0, minuti = 0, soli = 0;
    bool tempo = false;
    if (*scritto++ != '[') return NULL;
    for (char *fine; isdigit((unsigned char) *scritto); scritto = fine + (*fine == ' ')) {
        numero = strtoul(scritto, &fine, 10);
        const char unita = *fine;
        if (unita == ']') {
            soli = numero;
            continue;
        }
        if (unita == 'd') ore += 24 * numero;
        else if (unita == 'h') ore += numero;
        else if (unita == 'm') minuti = numero;
        else return NULL;
        tempo = true;
        fine++;
    }
    if (strncmp(scritto, "] ", 2) != 0) return NULL;
    snprintf(breve, lunga, ore ? "%luh" : tempo ? "%lum" : "%lu", ore ? ore : tempo ? minuti : soli);
    return scritto + 2;
}

/* La figura della riga con il tempo in fondo: grande come quella del tema, che è vuota, e senza altro. In `*spazio` i punti
 * che il titolo deve lasciare liberi, uguali per tutte le righe finché bastano tre cifre o lettere; in `*scelto` il colore per la riga scelta. */
static const char *figura_del_tempo(const char *breve, const misure_t *grande, int32_t *spazio, uint32_t *scelto) {
    static lettura_t scritte;
    static char del_tema[1024], file[96];
    static int segni[2 * SCRITTE_BREVI];
    static unsigned serie;
    char dove[1024];
    if (!nel_tema(dove, sizeof(dove), "tempi")) return NULL;
    if (strcmp(dove, del_tema) != 0) { /* resta aperta: serve a ogni riga */
        if (*del_tema) mu.mux_image_close(&scritte);
        *del_tema = 0;
        if (!mu.mux_image_open(&scritte, dove)) return NULL;
        if (!scritte.dati || !leggi_segni(&scritte, segni, SCRITTE_BREVI)) {
            mu.mux_image_close(&scritte);
            return NULL;
        }
        strcpy(del_tema, dove);
        serie++;
    }
    frase_t frase = {0};
    for (const char *c = breve; *c; c++) aggiungi(&frase, *c == 'h' ? ORE_BREVI : *c == 'm' ? MINUTI_BREVI : *c - '0');
    const int larga = (int) grande->larga, alta = (int) grande->alta, lunga = lunga_frase(&frase, segni);
    const int comune = lunga_frase(&(frase_t) {3, {8, 8, MINUTI_BREVI}}, segni);
    if (lunga + 2 * segni[0] > 2 * larga || alta < (int) scritte.alta / 2) return NULL;
    *spazio = (2 * segni[0] + (lunga > comune ? lunga : comune)) / 2;
    *scelto = punto(&scritte, segni[0], 0);

    butta_foto_vecchie();
    snprintf(file, sizeof(file), "%s/%s%u-%dx%d-%s.bmp", DOVE_FOTO, NOME_FOTO, serie, larga, alta, breve);
    if (access(file, R_OK) == 0) return file;
    uint32_t *punti = calloc((size_t) larga * (size_t) alta, sizeof(*punti));
    if (!punti) return NULL;
    scrivi_frase(punti, larga, (alta - (int) scritte.alta / 2) / 2, 2 * larga - segni[0], true, &frase, &scritte, segni);
    const bool scritta = scrivi_bmp(file, punti, (uint32_t) larga, (uint32_t) alta);
    free(punti);
    return scritta ? file : NULL;
}

/* muOS ha appena scritto «[tempo] titolo» nella riga e ora le mette la figura: quella giusta è con il tempo, e nel testo resta il titolo. */
static const void *tempo_in_fondo(elemento_t *figura, const void *fonte) {
    elemento_t *riga = mu.mux_get_parent(figura);
    if (!riga || vuota(fonte) || *(const char *) fonte != '/' || FIGLI(riga) != 2 || mu.mux_get_parent(riga) != *mu.ui_pnl_content) return fonte;
    elemento_t *testo = mu.mux_get_child(riga, 0);
    if (!mu.mux_is_kind(testo, mu.mux_text_kind)) return fonte;
    const char *scritto = mu.mux_text_get(testo), *titolo;
    char breve[16];
    misure_t grande;
    int32_t spazio;
    uint32_t scelto;
    if (!scritto || !(titolo = in_breve(scritto, breve, sizeof(breve)))) {
        const char *ora = mu.mux_image_get(figura); /* la riga è già a posto */
        return !vuota(ora) && strncmp(ora, DOVE_FOTO "/" NOME_FOTO, strlen(DOVE_FOTO "/" NOME_FOTO)) == 0 ? ora : fonte;
    }
    const char *nuova = mu.mux_image_probe(fonte, &grande) ? figura_del_tempo(breve, &grande, &spazio, &scelto) : NULL;
    char *solo = nuova ? strdup(titolo) : NULL;
    if (!solo) return fonte;
    mu.mux_text_set(testo, solo);
    free(solo);
    mu.mux_set_look(testo, MARGINE_DESTRO, (valore_t) {.numero = spazio}, 0);
    mu.mux_set_look(figura, TINTA, (valore_t) {.numero = (int32_t) scelto}, SCELTO);
    mu.mux_set_look(figura, TINTA_PIENA, (valore_t) {.numero = 255}, SCELTO);
    return nuova;
}

/* «2026-12-20 21:04» come nelle schede: «20 Dec, 21:04», o «20 Dec 2025». */
static bool data_in_breve(const char *scritta, char *breve, const size_t lunga) {
    static const char mesi[][4] = {"Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"};
    int anno, mese, giorno, ora, minuto, letti = 0;
    const time_t adesso = time(NULL);
    struct tm oggi;
    if (!scritta || sscanf(scritta, "%4d-%2d-%2d %2d:%2d%n", &anno, &mese, &giorno, &ora, &minuto, &letti) != 5 || scritta[letti]
        || mese < 1 || mese > 12 || !localtime_r(&adesso, &oggi))
        return false;
    if (anno == oggi.tm_year + 1900) snprintf(breve, lunga, "%d %s, %02d:%02d", giorno, mesi[mese - 1], ora, minuto);
    else snprintf(breve, lunga, "%d %s %d", giorno, mesi[mese - 1], anno);
    return true;
}

/* Il nome prende il posto che gli serve e il dato quello che resta; per muOS il nome al massimo ne ha metà, e tra i due ci sono 64 punti. */
static void nome_e_dato(elemento_t *riga, elemento_t *nome, elemento_t *dato, const bool a_tutta_larghezza) {
    char breve[32];
    rettangolo_t posto;
    if (data_in_breve(mu.mux_text_get(dato), breve, sizeof(breve))) mu.mux_text_set(dato, breve);
    if (a_tutta_larghezza) {
        const int32_t margine = mu.mux_get_look(*mu.ui_pnl_content, 0, MARGINE_SINISTRO).numero;
        mu.mux_set_look(riga, LARGHEZZA, (valore_t) {.numero = mu.mux_screen_width() - 2 * margine}, 0);
    }
    mu.mux_layout_now(riga);
    mu.mux_get_rect(riga, &posto);
    const int32_t larga = posto.destra - posto.sinistra + 1;
    mu.mux_set_look(nome, LARGHEZZA_MASSIMA, (valore_t) {.numero = larga * 3 / 4}, 0);
    mu.mux_set_look(nome, LARGHEZZA, (valore_t) {.numero = QUANTO_SERVE}, 0);
    mu.mux_layout_now(riga);
    mu.mux_get_rect(nome, &posto);
    mu.mux_set_look(dato, LARGHEZZA, (valore_t) {.numero = larga - (posto.destra - posto.sinistra + 1) - TRA_NOME_E_DATO}, 0);
}

static struct {
    elemento_t *elemento;
    char file[1024];
} scatto; /* in Screenshots: la foto a tutto schermo, vuota finché non si preme A, e di che file è */

static void scatto_tolto(segnale_t *segnale) {
    if (segnale->elemento == scatto.elemento) scatto.elemento = NULL;
}

/* La foto scelta va nella scheda; l'elemento a tutto schermo di muOS la riprende quando viene davanti. */
static const void *scatto_nella_scheda(elemento_t *e, const void *fonte) {
    int iniziale;
    const char *file = vuota(fonte) || *(const char *) fonte != '/' ? NULL : fonte;
    if (e != scatto.elemento) {
        if (!file || mu.mux_get_parent(e) != *mu.ui_screen || e == *mu.ui_img_wall) return fonte;
        mu.mux_listen(e, SEGNALE_TOLTO, scatto_tolto, NULL);
        scatto.elemento = e;
    }
    if (!file || access(file, R_OK) != 0) return fonte;
    snprintf(scatto.file, sizeof(scatto.file), "%s", file);
    snprintf(salvata.foto, sizeof(salvata.foto), "%s", file);
    salvata.tipo = SCATTO;
    mu.mostra_foto(scatto.file, NULL, &iniziale);
    return mu.ui_img_blank;
}

/* Themes, Theme Downloader e Boot Logo: in mezzo al riquadro largo quanto l'anteprima più larga che muOS mostra. */
static void in_mezzo(richiesta_t *figura) {
    misure_t sue;
    if (!figura->percorso || figura->larga <= 0 || figura->alta <= 0 || !mu.mux_image_probe(figura->percorso, &sue) || !sue.larga || !sue.alta) return;
    int32_t larga = figura->larga;
    if ((uint64_t) sue.larga * (uint32_t) figura->alta < (uint64_t) sue.alta * (uint32_t) figura->larga)
        larga = (int32_t) ((uint64_t) sue.larga * (uint32_t) figura->alta / sue.alta);
    figura->ancora = A_DESTRA;
    figura->margini[1] = (int16_t) (figura->margini[1] + (figura->larga - larga) / 2);
    figura->margini[2] = figura->margini[3] = 0;
}

/* ---- nomi delle cartelle ---- */

/* muOS cerca la figura di una cartella o di una raccolta con il suo nome preciso, maiuscole a parte. Quando non la trova si prova qui, con la
 * tabella del tema (`cartelle.py`): il nome senza spazi né simboli, poi senza le parole di contorno, poi il pezzo più lungo che si conosce, e
 * per ultimo con qualche lettera sbagliata. I nomi di altre cose sono nella tabella con un trattino, così MSX non diventa PSX. */

#define PAROLE 16
#define LUNGO 96 /* il nome più lungo che si guarda */

typedef struct {
    const char *nome, *scheda;
    int lungo;
    bool da_sola; /* una parola di tutti i giorni: dentro un altro nome non vuol dire niente */
} cartella_t;

static struct {
    char *testo, tema[1024];
    cartella_t *voci;
    int quante;
} cartelle;

/* La tabella è in ordine alfabetico, una voce per riga: nome, scheda e «=» se il nome vale solo da solo. */
static void leggi_tabella(void) {
    if (!*mu.theme_base || strcmp(cartelle.tema, *mu.theme_base) == 0) return;
    free(cartelle.testo);
    free(cartelle.voci);
    memset(&cartelle, 0, sizeof(cartelle));
    snprintf(cartelle.tema, sizeof(cartelle.tema), "%s", *mu.theme_base);
    char dove[1100];
    snprintf(dove, sizeof(dove), "%s/image/scorrimento/cartelle.tsv", cartelle.tema);
    FILE *file = fopen(dove, "rb");
    if (!file) return;
    struct stat stato;
    if (fstat(fileno(file), &stato) == 0 && stato.st_size > 0 && stato.st_size < 1 << 20) {
        const size_t lungo = (size_t) stato.st_size;
        cartelle.testo = malloc(lungo + 1);
        if (cartelle.testo && fread(cartelle.testo, lungo, 1, file) == 1) {
            cartelle.testo[lungo] = 0;
            int righe = 1;
            for (const char *c = cartelle.testo; *c; c++) righe += *c == '\n';
            cartelle.voci = malloc((size_t) righe * sizeof(*cartelle.voci));
            char *resto = NULL;
            for (char *riga = strtok_r(cartelle.testo, "\n", &resto); riga && cartelle.voci; riga = strtok_r(NULL, "\n", &resto)) {
                char *scheda = strchr(riga, '\t');
                if (!scheda) continue;
                *scheda++ = 0;
                char *segno = strchr(scheda, '\t');
                if (segno) *segno = 0;
                cartelle.voci[cartelle.quante++] = (cartella_t) {riga, scheda, (int) strlen(riga), segno != NULL};
            }
        }
    }
    fclose(file);
}

static int confronta_cartelle(const void *nome, const void *voce) { return strcmp(nome, ((const cartella_t *) voce)->nome); }

static const char *scheda_esatta(const char *nome, const bool intero) {
    const cartella_t *voce = cartelle.quante ? bsearch(nome, cartelle.voci, (size_t) cartelle.quante, sizeof(*cartelle.voci), confronta_cartelle) : NULL;
    return voce && (intero || !voce->da_sola) ? voce->scheda : NULL;
}

/* Quante lettere da aggiungere, togliere, cambiare o scambiare con la vicina; oltre `massimo` non importa quante. */
static int errori(const char *a, const int la, const char *b, const int lb, const int massimo) {
    int righe[3][LUNGO + 1];
    if (la - lb > massimo || lb - la > massimo) return massimo + 1;
    for (int k = 0; k <= lb; k++) righe[0][k] = k;
    for (int i = 1; i <= la; i++) {
        int *ora = righe[i % 3], *su = righe[(i + 2) % 3], *prima = righe[(i + 1) % 3], minimo = ora[0] = i;
        for (int k = 1; k <= lb; k++) {
            int n = su[k - 1] + (a[i - 1] != b[k - 1]);
            if (su[k] + 1 < n) n = su[k] + 1;
            if (ora[k - 1] + 1 < n) n = ora[k - 1] + 1;
            if (i > 1 && k > 1 && a[i - 1] == b[k - 2] && a[i - 2] == b[k - 1] && prima[k - 2] + 1 < n) n = prima[k - 2] + 1;
            ora[k] = n;
            if (n < minimo) minimo = n;
        }
        if (minimo > massimo) return minimo;
    }
    return righe[la % 3][lb];
}

/* Un numero diverso è un'altra console. */
static bool stesse_cifre(const char *a, const char *b) {
    for (;; a++, b++) {
        while (*a && !isdigit((unsigned char) *a)) a++;
        while (*b && !isdigit((unsigned char) *b)) b++;
        if (*a != *b) return false;
        if (!*a) return true;
    }
}

/* Un errore da cinque lettere in su, due da undici. Se due console diverse sono altrettanto vicine non si sceglie. */
static const char *scheda_simile(const char *nome, const int massimo) {
    const int lungo = (int) strlen(nome);
    int minimo = lungo < 5 ? 0 : lungo < 11 || massimo < 2 ? 1 : 2;
    const char *scheda = NULL;
    bool pari = false;
    if (!minimo) return NULL;
    for (int i = 0; i < cartelle.quante; i++) {
        const cartella_t *voce = &cartelle.voci[i];
        if (voce->lungo < 5 || voce->lungo > LUNGO || !stesse_cifre(nome, voce->nome)) continue;
        const int n = errori(nome, lungo, voce->nome, voce->lungo, minimo);
        if (n > minimo || (n == 2 && voce->lungo < 11)) continue;
        if (n < minimo || !scheda) scheda = voce->scheda, pari = false;
        else if (strcmp(scheda, voce->scheda) != 0) pari = true;
        minimo = n;
    }
    return pari ? NULL : scheda;
}

static bool di_contorno(const char *parola) {
    static const char *parole[] = {
        "all", "and", "best", "cartella", "classic", "classics", "collection", "complete", "console", "en", "eng", "english", "eu", "eur", "europe",
        "folder", "full", "games", "giochi", "gioco", "hack", "hacks", "homebrew", "ita", "italian", "italiano", "japan", "japanese", "jeux",
        "jp", "jpn", "juegos", "my", "new", "of", "old", "other", "rom", "romhacks", "roms", "romset", "set", "spiele", "the", "top", "translated",
        "translations", "us", "usa", "world",
    };
    for (size_t i = 0; i < sizeof(parole) / sizeof(*parole); i++)
        if (strcmp(parola, parole[i]) == 0) return true;
    return false;
}

static const char *unisci(char *dove, char parole[][LUNGO + 1], const int da, const int a) {
    *dove = 0;
    for (int i = da; i < a; i++) strcat(dove, parole[i]); /* insieme non sono più lunghe del nome, tagliato a LUNGO */
    return dove;
}

/* Il nome della scheda del tema per una cartella che si chiama così; NULL se non si riconosce. */
static const char *scheda_della_cartella(const char *nome) {
    char parole[PAROLE][LUNGO + 1], unite[LUNGO + 1];
    int quante = 0, lunga = 0, letti = 0;
    for (const char *c = nome;; c++) {
        const unsigned char lettera = (unsigned char) *c;
        if (lettera >= 128 || lettera == '\'') continue; /* una lettera accentata manca e basta: «Pokémon» è «pokmon» */
        if (isalnum(lettera) && quante < PAROLE && letti < LUNGO) {
            parole[quante][lunga++] = (char) tolower(lettera);
            letti++;
        } else if (lunga) {
            parole[quante][lunga] = 0;
            if (strcmp(parole[quante], "colour") == 0) strcpy(parole[quante], "color");
            quante++, lunga = 0;
        }
        if (!lettera) break;
    }
    const char *scheda = scheda_esatta(unisci(unite, parole, 0, quante), true);
    if (scheda || !quante) return scheda;
    if ((scheda = scheda_simile(unite, 1))) return scheda;

    /* Senza le parole di contorno e senza un numero d'ordine davanti */
    int restano = 0;
    for (int i = 0; i < quante; i++) {
        const bool ordine = i == 0 && strspn(parole[i], "0123456789") == strlen(parole[i]) && strlen(parole[i]) < 4;
        if (ordine || di_contorno(parole[i])) continue;
        memmove(parole[restano], parole[i], sizeof(parole[i]));
        restano++;
    }
    if (!restano) return NULL;
    const size_t intero = strlen(unisci(unite, parole, 0, restano));
    if ((scheda = scheda_esatta(unite, true)) || (scheda = scheda_simile(unite, 1))) return scheda;
    const char *simile = scheda_simile(unite, 2);

    /* Il pezzo più lungo che è un nome intero. Se dopo c'è un numero è un'altra cosa: «PlayStation 6». Un pezzo piccolo vale meno di due errori */
    size_t lungo = 2;
    for (int da = 0; da < restano; da++)
        for (int a = da + 1; a <= restano; a++) {
            if (strlen(unisci(unite, parole, da, a)) <= lungo || (a < restano && isdigit((unsigned char) *parole[a]))) continue;
            const char *sua = scheda_esatta(unite, false);
            if (sua) scheda = sua, lungo = strlen(unite);
        }
    return simile && lungo * 10 < intero * 7 ? simile : scheda;
}

/* ---- funzioni di muOS sostituite ---- */

/* Il nome preciso, e una figura messa da chi usa la console, vengono prima. */
__attribute__((visibility("default"))) int load_media_catalogue(
    const char *catalogo, const char *nome, const char *altro, const char *di_scorta, const char *schermo, const char *tipo, char *figura,
    const size_t lunga
) {
    if (!mu.cerca_figura) return 0;
    const int trovata = mu.cerca_figura(catalogo, nome, altro, di_scorta, schermo, tipo, figura, lunga);
    if (!mu.pronto || !catalogo || !nome || !di_scorta || !tipo || strcmp(tipo, "box") != 0
        || (strcmp(catalogo, "Folder") != 0 && strcmp(catalogo, "Collection") != 0))
        return trovata;
    const char *file = trovata ? strrchr(figura, '/') : NULL;
    const size_t scorta = strlen(di_scorta);
    if (trovata && (!file || strncasecmp(file + 1, di_scorta, scorta) != 0 || file[1 + scorta] != '.')) return trovata;
    leggi_tabella();
    const char *scheda = scheda_della_cartella(nome);
    char sua[1024];
    if (!scheda || *scheda == '-' || lunga > sizeof(sua) * 8 || !mu.cerca_figura(catalogo, scheda, "", "", schermo, tipo, sua, sizeof(sua))
        || strlen(sua) >= lunga)
        return trovata;
    strcpy(figura, sua);
    return 1;
}

/* Explore mostra il messaggio prima di caricare lo sfondo, Collection e History dopo: si guarda in tutti e due i momenti. */
__attribute__((visibility("default"))) void empty_state_show(const char *titolo, const char *consiglio) {
    if (!mu.mostra_vuoto) return;
    mu.mostra_vuoto(titolo, consiglio);
    if (!mu.pronto || !*mu.ui_screen) return;
    if (vuoto != *mu.ui_screen) mu.mux_listen(*mu.ui_screen, SEGNALE_TOLTO, schermo_tolto, NULL);
    vuoto = *mu.ui_screen;
    scegli_sfondo();
}

__attribute__((visibility("default"))) void empty_state_hide(void) {
    const bool era_vuoto = vuoto && vuoto == *mu.ui_screen;
    vuoto = NULL;
    if (mu.pronto && era_vuoto) scegli_sfondo();
    if (mu.togli_vuoto) mu.togli_vuoto();
}

__attribute__((visibility("default"))) void load_wallpaper(
    elemento_t *schermo, gruppo_t *gruppo, elemento_t *immagine, const int tipo
) {
    if (!mu.carica_sfondo) return;
    mu.carica_sfondo(schermo, gruppo, immagine, tipo);
    if (!mu.pronto) return;
    scegli_sfondo();
    /* Nel riepilogo resterebbe la figura del gioco che era scelto. */
    if (siamo_in("muxactglobal") && !vuota(mu.mux_image_get(*mu.ui_img_box))) mu.clear_box_image();
}

__attribute__((visibility("default"))) elemento_t *build_message_panel(
    const void *tema, const void *console, elemento_t **scritta
) {
    if (!mu.fai_messaggio) return NULL;
    elemento_t *fascia = mu.fai_messaggio(tema, console, scritta);
    const elemento_t *elenco = mu.pronto ? *mu.ui_pnl_content : NULL;
    char radice[1024];
    if (!fascia || !elenco || !mu.mux_exists(elenco) || !*mu.theme_base) return fascia;
    const int scritti = snprintf(radice, sizeof(radice), "%s/%s", *mu.theme_base, mu.mux_dim);
    if (scritti < 0 || (size_t) scritti >= sizeof(radice) || !tema_adatto(scritti, radice)) return fascia;

    const int32_t margine = mu.mux_get_look(elenco, 0, MARGINE_SINISTRO).numero - filo_del_tema();
    const int32_t fondo = mu.mux_get_look(elenco, 0, Y).numero + mu.mux_get_look(elenco, 0, ALTEZZA).numero + filo_del_tema();
    /* Con più messaggi insieme muOS riscrive la Y di ognuno, contata dal basso: lo spostamento resta. */
    const int32_t suo_fondo = mu.mux_screen_height() + mu.mux_get_look(fascia, 0, Y).numero;
    mu.mux_set_look(fascia, LARGHEZZA, (valore_t) {.numero = mu.mux_screen_width() - 2 * margine}, 0);
    mu.mux_set_look(fascia, SPOSTA_Y, (valore_t) {.numero = fondo - suo_fondo}, 0);
    return fascia;
}

__attribute__((visibility("default"))) void mascot_remove(void) {
    if (mu.pronto) spegni_cornice();
    if (mu.via_mascotte) mu.via_mascotte();
}

/* muOS tiene l'indirizzo della cornice anche quando la schermata non c'è più. Riaperto il menu, toglie ciò che trova lì: un elemento nuovo finito per caso
 * allo stesso indirizzo, e se è la cella scelta il menu cade (31/12/2026). Deve dimenticarla insieme alla schermata. */
static elemento_t *con_la_cornice;

static void dimentica_la_cornice(segnale_t *segnale) {
    if (segnale->elemento != con_la_cornice) return;
    con_la_cornice = NULL;
    mascot_remove();
}

__attribute__((visibility("default"))) void mascot_follow(elemento_t *schermo, elemento_t *cella) {
    if (!mu.segui) return;
    if (mu.pronto && cella && l.cornice && mu.mux_exists(l.cornice) && mu.mux_get_parent(l.cornice) == schermo
        && l.griglia == *mu.ui_pnl_grid && mu.mux_get_parent(cella) == l.griglia) {
        sposta_cornice(cella);
        return;
    }
    mu.segui(schermo, cella);
    if (!mu.pronto) return;
    if (schermo != con_la_cornice) mu.mux_listen(schermo, SEGNALE_TOLTO, dimentica_la_cornice, NULL);
    con_la_cornice = schermo;
    accendi_cornice(schermo, cella);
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
    if (mu.pronto && e && siamo_in("muxactivity")) fonte = tempo_in_fondo(e, fonte);
    else if (mu.pronto && e && siamo_in("muxshot")) fonte = scatto_nella_scheda(e, fonte);
    mu.metti_figura(e, fonte);
    if (!mu.pronto || !e || e != f.immagine) return;
    f.cambiata = true;
    /* Svuotata senza che ne stia arrivando un'altra: la voce non ha figura. */
    if (vuota(fonte) && !f.caricando) f.in_arrivo = false;
}

__attribute__((visibility("default"))) int resolve_save_screenshot(const char *contenuto, const int dove, char *foto, const size_t lunga) {
    if (!mu.trova_foto) return 0;
    const int trovata = mu.trova_foto(contenuto, dove, foto, lunga);
    if (mu.pronto && trovata) {
        const int scritti = snprintf(salvata.foto, sizeof(salvata.foto), "%s", foto);
        if (scritti < 0 || (size_t) scritti >= sizeof(salvata.foto)) *salvata.foto = 0;
        salvata.gioco = mu.activity_key_hash(contenuto);
        salvata.tipo = SALVATAGGIO;
    }
    return trovata;
}

__attribute__((visibility("default"))) char *get_content_path(const char *percorso) {
    if (mu.pronto && percorso && strcmp(mu.mux_module, "muxactivity") == 0) snprintf(gioco_scelto, sizeof(gioco_scelto), "%s", percorso);
    return mu.cartella_di ? mu.cartella_di(percorso) : NULL;
}

/* Come in History, se lì si è scelto di vedere i salvataggi; per un gioco che non ne ha resta la copertina. */
__attribute__((visibility("default"))) void render_image_refresh(
    const char *tipo, char *catalogo, char *nome, elemento_t *finestre[], int *iniziale
) {
    char foto[1024];
    if (mu.pronto && *gioco_scelto && strcmp(tipo, "box") == 0 && siamo_in("muxactivity")
        && resolve_save_screenshot(gioco_scelto, 2, foto, sizeof(foto))) {
        salvata.tipo = ATTIVITA;
        mu.mostra_foto(foto, finestre, iniziale);
    } else if (mu.mostra_copertina) mu.mostra_copertina(tipo, catalogo, nome, finestre, iniziale);
}

__attribute__((visibility("default"))) void adjust_label_value_width(const elemento_t *riga, const elemento_t *nome, elemento_t *dato) {
    const bool tutti = mu.pronto && siamo_in("muxactglobal"), uno = mu.pronto && !tutti && siamo_in("muxactdetail");
    if (uno) mu.mux_clear_trait(*mu.ui_img_box, NASCOSTO); /* la scheda del gioco resta accanto ai suoi dati */
    if (tutti || uno) nome_e_dato((elemento_t *) riga, (elemento_t *) nome, dato, tutti);
    else if (mu.dividi_riga) mu.dividi_riga(riga, nome, dato);
}

__attribute__((visibility("default"))) void mux_set_order(elemento_t *e, const int posto) {
    if (!mu.metti_in_ordine) return;
    if (mu.pronto && e && e == scatto.elemento && siamo_in("muxshot"))
        mu.metti_figura(e, posto < 0 ? (const void *) scatto.file : mu.ui_img_blank); /* davanti a tutto, o di nuovo in fondo */
    mu.metti_in_ordine(e, posto);
}

/* La struttura di muOS comincia con il percorso ed è più grande di due registri: arriva come puntatore. */
__attribute__((visibility("default"))) void update_image(elemento_t *e, const richiesta_t *figura_nuova) {
    if (!mu.carica_figura) return;
    richiesta_t sua = *figura_nuova;
    const char *scheda = mu.pronto && e && e == *mu.ui_img_box ? scheda_di(sua.percorso) : NULL;
    if (scheda) {
        sua.percorso = scheda;
        sua.larga = sua.alta = 0;
        if (salvata.tipo == SCATTO) {
            const int32_t bordo = mu.mux_get_look(*mu.ui_pnl_content, 0, MARGINE_SINISTRO).numero - filo_del_tema();
            sua.ancora = A_DESTRA;
            memcpy(sua.margini, (const int16_t[4]) {0, (int16_t) bordo, 0, 0}, sizeof(sua.margini));
        }
    } else if (mu.pronto && e && e == *mu.ui_img_box && (siamo_in("muxtheme") || siamo_in("muxthemedown") || siamo_in("muxlogo"))) in_mezzo(&sua);
    f.caricando = e && e == f.immagine;
    mu.carica_figura(e, &sua);
    if (f.caricando) f.in_arrivo = sua.percorso && access(sua.percorso, R_OK) == 0;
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
           && mu.via_mascotte && mu.metti_figura && mu.carica_figura && mu.trova_foto && mu.mostra_foto && mu.mostra_copertina && mu.cartella_di
           && mu.dividi_riga && mu.metti_in_ordine && mu.cerca_figura && mu.muovi_lista && mu.carica_sfondo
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
    mu.carica_figura = (void (*)(elemento_t *, const richiesta_t *)) dlsym(RTLD_NEXT, "update_image");
    mu.trova_foto = (int (*)(const char *, int, char *, size_t)) dlsym(RTLD_NEXT, "resolve_save_screenshot");
    mu.mostra_foto = (void (*)(const char *, elemento_t **, int *)) dlsym(RTLD_NEXT, "render_save_screenshot");
    mu.mostra_copertina = (void (*)(const char *, char *, char *, elemento_t **, int *)) dlsym(RTLD_NEXT, "render_image_refresh");
    mu.cartella_di = (char *(*) (const char *) ) dlsym(RTLD_NEXT, "get_content_path");
    mu.dividi_riga = (void (*)(const elemento_t *, const elemento_t *, elemento_t *)) dlsym(RTLD_NEXT, "adjust_label_value_width");
    mu.metti_in_ordine = (void (*)(elemento_t *, int)) dlsym(RTLD_NEXT, "mux_set_order");
    mu.cerca_figura = (int (*)(const char *, const char *, const char *, const char *, const char *, const char *, char *, size_t)) dlsym(
        RTLD_NEXT, "load_media_catalogue"
    );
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
