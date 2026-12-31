/* Prova sul portatile della figura a destra, delle foto dei salvataggi, degli elenchi vuoti, dei messaggi e delle barre: un muOS finto che disegna in memoria, senza console.
 * Ogni fotogramma si confronta punto per punto con quello atteso, calcolato qui in un altro modo.
 *   prova_figura.sh */
#define DOVE_FOTO "/tmp/prova-figura-foto"
#include "scorrimento.c"
#include <math.h>

enum { W = 320, H = 300, LARGA = 200, ALTA = 280, SX = 100, SY = 10 };

typedef struct falso {
    uint8_t testa[96]; /* child_count e state stanno qui dentro */
    rettangolo_t posto;
    const void *fonte;
    struct falso *figli[4], *padre;
    const char *testo;
    int32_t misure[MOTO];
    bool tolto;
} falso_t;

static const uint32_t CARTA = 0xffd0d0d0;
static uint32_t schermo[H][W];
static rettangolo_t taglio;
static uint32_t ora;
static movimento_t moto;
static int ridisegni, vivi, bitmap_vive, falliti;
static falso_t pannello_finto, immagine_finta;
static const punti_t vuota_finta = {2, 1, 1, 4, (const uint8_t[4]) {0}};
static elemento_t *f_pannello = (elemento_t *) &pannello_finto, *f_immagine = (elemento_t *) &immagine_finta;
static int griglia_finta;
static const void *un_tipo = "figura";

/* Un file, per muOS: il percorso al posto dei punti. */
static struct { const char *nome; const punti_t *punti; } file_finti[2] = {{.nome = "/uno.png"}, {.nome = "/due.png"}};
static bool da_file;
static int aperti;
static const punti_t *leggi(const void *fonte) {
    for (int i = 0; i < 2; i++)
        if (fonte == file_finti[i].nome) return file_finti[i].punti;
    return fonte;
}

static falso_t *di(const elemento_t *e) { return (falso_t *) e; }
static void m_listen(elemento_t *e, int s, void (*g)(segnale_t *), void *d) { (void) e, (void) s, (void) g, (void) d; }
static bool m_exists(const elemento_t *e) { return e && !di(e)->tolto; }
static elemento_t *m_child(const elemento_t *e, int32_t i) { return (elemento_t *) di(e)->figli[i]; }
static void m_rect(const elemento_t *e, rettangolo_t *r) { *r = di(e)->posto; }
static rettangolo_t m_content(const elemento_t *e) { return di(e)->posto; }
static valore_t m_look(const elemento_t *e, uint32_t p, int q) { (void) e, (void) p, (void) q; return (valore_t) {.puntatore = NULL}; }
static void m_set_look(elemento_t *e, int p, valore_t v, uint32_t q) {
    (void) q;
    if (p == LARGHEZZA) di(e)->posto = (rettangolo_t) {0, 0, v.numero - 1, di(e)->posto.basso};
    if (p == ALTEZZA) di(e)->posto.alto = 0, di(e)->posto.basso = v.numero - 1;
}
static uint8_t m_alpha(const elemento_t *e, uint32_t p) { (void) e, (void) p; return 255; }
static void m_repaint(const elemento_t *e) { (void) e; ridisegni++; }
static pittore_t *m_painter(const segnale_t *s) { (void) s; return (pittore_t *) &taglio; }
static void m_draw(pittore_t *p, elemento_t *e) {
    (void) p;
    const punti_t *punti = leggi(di(e)->fonte);
    if (!punti) return;
    for (int32_t y = taglio.alto; y <= taglio.basso; y++)
        for (int32_t x = taglio.sinistra; x <= taglio.destra; x++) {
            const int32_t a = x - di(e)->posto.sinistra, b = y - di(e)->posto.alto;
            if (a < 0 || b < 0 || a >= (int32_t) punti->larga || b >= (int32_t) punti->alta) continue;
            const uint32_t v = ((const uint32_t *) punti->dati)[b * (int32_t) punti->larga + a];
            if (v >> 24) schermo[y][x] = v;
        }
}
static bool m_narrow(pittore_t *p, const rettangolo_t *dove, rettangolo_t *prima) {
    (void) p;
    *prima = taglio;
    rettangolo_t nuovo;
    if (!incontra(&nuovo, &taglio, dove)) return false;
    taglio = nuovo;
    return true;
}
static void m_restore(pittore_t *p, const rettangolo_t *prima) { (void) p; taglio = *prima; }
static void m_shift(elemento_t *e, int32_t x, int32_t y) {
    rettangolo_t *r = &di(e)->posto;
    r->sinistra += x, r->destra += x, r->alto += y, r->basso += y;
}
static void m_run(elemento_t *e) { (void) e; }
static elemento_t *m_new(elemento_t *padre) { (void) padre; vivi++; return calloc(1, sizeof(falso_t)); }
static void m_remove(elemento_t *e) { vivi--; free(e); }
static bool m_kind(const elemento_t *e, const void *t) { (void) e, (void) t; return true; }
static const void *m_get(const elemento_t *e) { return di(e)->fonte; }
static uint16_t m_zoom(const elemento_t *e) { (void) e; return 256; }
static void m_set_zoom(elemento_t *e, uint16_t z) { (void) e, (void) z; }
static void m_forget(const void *q) { (void) q; }
static uint32_t m_clock(void) { return ora; }
static int32_t m_larga(void) { return 720; }
static movimento_t *m_start(const movimento_t *m) { moto = *m; m->applica(m->bersaglio, m->da); return &moto; }
static bool m_stop(void *b, void (*a)(void *, int32_t)) { (void) b, (void) a; moto.tempo = 0; return true; }
static void m_metti(elemento_t *e, const void *fonte) { di(e)->fonte = fonte; }
static punti_t *m_bitmap(int32_t w, int32_t h, uint32_t formato) {
    punti_t *p = malloc(sizeof(*p));
    *p = (punti_t) {formato, (uint32_t) w, (uint32_t) h, (uint32_t) (w * h * 4), calloc(1, (size_t) (w * h * 4))};
    bitmap_vive++;
    return p;
}
static bool m_apri(lettura_t *l, const void *fonte) {
    const punti_t *p = leggi(fonte);
    *l = (lettura_t) {.fonte = fonte, .dati = p->dati, .formato = p->formato, .larga = p->larga, .alta = p->alta};
    aperti++;
    return true;
}
static void m_chiudi(lettura_t *l) { l->dati = NULL; aperti--; }
static void m_libera(punti_t *p) { free((void *) p->dati); free(p); bitmap_vive--; }

/* Una scheda: contorno, disegno dentro, casa a sinistra, anno a destra. */
typedef struct { int larga, alta, disegno, casa, anno; } scheda_t;

static void riempi(punti_t *p, const int x0, const int y0, const int x1, const int y1, const uint32_t colore, const int seme) {
    for (int y = y0; y < y1; y++)
        for (int x = x0; x < x1; x++)
            ((uint32_t *) p->dati)[y * LARGA + x] = seme ? 0xff000000u | (uint32_t) ((x * 7 + y * 13 + seme * 29) & 255) * 0x010101u
                                                             | (uint32_t) seme << 18 : colore;
}
static punti_t *fai(const scheda_t s) {
    punti_t *p = m_bitmap(LARGA, ALTA, 2);
    const int x = (LARGA - s.larga) / 2, y = (ALTA - 30 - s.alta) / 2;
    riempi(p, x, y, x + s.larga, y + s.alta, 0xff202020, 0);
    riempi(p, x + 3, y + 3, x + s.larga - 3, y + s.alta - 3, 0, s.disegno);
    riempi(p, x, y + s.alta + 8, x + 50, y + s.alta + 24, 0, s.casa);
    riempi(p, x + s.larga - 40, y + s.alta + 8, x + s.larga, y + s.alta + 24, 0, s.anno);
    return p;
}

/* Una targa delle console: tutta opaca, con la figura sopra e due righe di scritte sotto. */
static punti_t *targa(const int disegno, const int sinistra, const int destra) {
    punti_t *p = m_bitmap(LARGA, ALTA, 2);
    riempi(p, 0, 0, LARGA, ALTA, 0xff202020 + (uint32_t) disegno * 0x020102, 0); /* mai due contorni identici */
    riempi(p, 3, 3, LARGA - 3, 200, 0, disegno);
    riempi(p, 3, 203, LARGA - 3, ALTA - 3, 0xfff0f0f0, 0);
    riempi(p, 3, 240, LARGA - 3, 241, 0xff909090, 0);
    riempi(p, 20, 212, 60, 228, 0, sinistra);
    riempi(p, 120, 212, 185, 228, 0, destra);
    riempi(p, 12, 250, 60, 266, 0, 9);
    for (int x = 3; x < LARGA; x += LARGA - 8) { /* il colore del campo sfuma negli angoli e sul filo della tabella */
        riempi(p, x, 201, x + 2, 203, 0, disegno);
        riempi(p, x, 212, x + 2, 228, 0, disegno);
        riempi(p, x, 240, x + 2, 241, 0, disegno);
        riempi(p, x, 274, x + 2, 276, 0, disegno);
    }
    return p;
}

static void disegna_tutto(void) {
    for (int y = 0; y < H; y++)
        for (int x = 0; x < W; x++) schermo[y][x] = CARTA;
    taglio = (rettangolo_t) {0, 0, W - 1, H - 1};
    segnale_t s = {.elemento = f_pannello};
    FIGLI(f_pannello) = 1;
    figura_al_disegno(&s);
    for (int i = 0; i < FIGLI(f_pannello); i++) m_draw(NULL, m_child(f_pannello, i));
    figura_disegnata(&s);
}
static uint32_t atteso_di(const punti_t *p, const int x, const int y) {
    const uint32_t v = p && x >= 0 && y >= 0 && x < LARGA && y < ALTA ? ((const uint32_t *) p->dati)[y * LARGA + x] : 0;
    return v >> 24 ? v : CARTA;
}
static void esito(const bool bene, const char *che) {
    printf("%s  %s\n", bene ? "bene" : "MALE", che);
    falliti += !bene;
}

/* Elenchi vuoti e pieni: un tema finto con due sfondi per muxcollect e muxplore. */
static char sfondo[1024], tema_finto[] = "/tmp/prova-figura-XXXXXX", sfondo_di_muos[1024];
static int cambi;
static void m_sfondo(elemento_t *e, const void *fonte) { snprintf(sfondo, sizeof(sfondo), "%s", (const char *) fonte), di(e)->fonte = sfondo, cambi++; }
static void m_carica(elemento_t *s, gruppo_t *g, elemento_t *i, int t) { (void) s, (void) g, (void) t; m_sfondo(i, sfondo_di_muos); }
static void m_fermo(elemento_t *s, gruppo_t *g, elemento_t *i, int t) { (void) s, (void) g, (void) i, (void) t; }
static void m_vuoto(const char *t, const char *c) { (void) t, (void) c; }
static void m_pieno(void) {}
static bool ora_c_e(const char *nome) {
    char atteso[1024];
    snprintf(atteso, sizeof(atteso), "%s/image/wall/%s.png", tema_finto, nome);
    return strcmp(sfondo, atteso) == 0;
}
static void sfondo_di(const char *nome) { snprintf(sfondo_di_muos, sizeof(sfondo_di_muos), "%s/image/wall/%s.png", tema_finto, nome); }

static void prova_vuoti(void) {
    char comando[4096];
    if (!mkdtemp(tema_finto)) return esito(false, "cartella di prova");
    snprintf(comando, sizeof(comando), "cd %s && mkdir -p image/scorrimento image/wall/{muxcollect,muxhistory,muxplore,muxlaunch,muxsearch} && "
             "touch image/wall/{muxcollect,muxcollect/default,muxhistory,muxhistory/vuoto,muxplore,muxplore/default,muxlaunch,muxlaunch/explore,muxsearch,muxsearch/lookup}.png", tema_finto);
    char bash[4200];
    snprintf(bash, sizeof(bash), "bash -c '%s'", comando);
    if (system(bash)) return esito(false, "cartella di prova");
    falso_t schermo_a = {0}, schermo_b = {0}, parete = {0};
    static int voce;
    mu.current_item_index = &voce;
    elemento_t *schermo_ora = (elemento_t *) &schermo_a, *parete_ora = (elemento_t *) &parete;
    mu.metti_figura = m_sfondo, mu.carica_sfondo = m_carica, mu.mostra_vuoto = m_vuoto, mu.togli_vuoto = m_pieno;
    mu.ui_screen = &schermo_ora, mu.ui_img_wall = &parete_ora, mu.current_wall = sfondo_di_muos, mu.pronto = true;

    mu.mux_image_get = m_get;

    sfondo_di("muxhistory"); /* in Collection e History muOS sceglie questo, voci o non voci */
    load_wallpaper(schermo_ora, NULL, parete_ora, 0);
    esito(ora_c_e("muxhistory"), "elenco pieno: le due schede che muOS mette da solo");
    empty_state_show("Nothing", NULL);
    esito(ora_c_e("muxhistory/vuoto"), "elenco vuoto: riquadro largo");
    load_wallpaper(schermo_ora, NULL, parete_ora, 0);
    esito(ora_c_e("muxhistory/vuoto"), "elenco vuoto, messaggio prima dello sfondo: riquadro largo");
    empty_state_hide();
    esito(ora_c_e("muxhistory"), "arriva la prima voce: di nuovo due schede");

    /* I temi fino alla 1.2: due schede solo con la libreria */
    sfondo_di("muxcollect");
    load_wallpaper(schermo_ora, NULL, parete_ora, 0);
    esito(ora_c_e("muxcollect/default"), "elenco pieno: due schede");
    empty_state_show("Nothing", NULL);
    esito(ora_c_e("muxcollect"), "vuoto, messaggio dopo lo sfondo: riquadro largo");
    load_wallpaper(schermo_ora, NULL, parete_ora, 0);
    esito(ora_c_e("muxcollect"), "vuoto, messaggio prima dello sfondo: riquadro largo");
    empty_state_hide();
    esito(ora_c_e("muxcollect/default"), "arriva la prima voce: due schede");
    empty_state_show("Nothing", NULL);
    schermo_tolto(&(segnale_t) {.elemento = schermo_ora});
    load_wallpaper(schermo_ora, NULL, parete_ora, 0);
    esito(ora_c_e("muxcollect/default"), "schermata nuova allo stesso indirizzo di una vuota: due schede");
    empty_state_show("Nothing", NULL);
    schermo_ora = (elemento_t *) &schermo_b;
    load_wallpaper(schermo_ora, NULL, parete_ora, 0);
    esito(ora_c_e("muxcollect/default"), "un'altra schermata: due schede");
    mu.carica_sfondo = m_fermo; /* muOS non rimette uno sfondo che crede già lì */
    cambi = 0;
    for (int i = 0; i < 5; i++) load_wallpaper(schermo_ora, NULL, parete_ora, 0);
    esito(!cambi, "spostandosi nell'elenco lo sfondo non si ricarica");
    mu.carica_sfondo = m_carica;
    sfondo_di("muxplore/default"); /* in Explore muOS sceglie bene, ma una cartella vuota dopo una piena tiene quello di prima */
    load_wallpaper(schermo_ora, NULL, parete_ora, 0);
    esito(ora_c_e("muxplore/default"), "Explore pieno: due schede, come muOS");
    empty_state_show("Nothing", NULL);
    esito(ora_c_e("muxplore"), "Explore, cartella vuota dopo una piena: riquadro largo");
    empty_state_hide();
    sfondo_di("muxshot");
    load_wallpaper(schermo_ora, NULL, parete_ora, 0);
    empty_state_show("Nothing", NULL);
    esito(ora_c_e("muxshot"), "schermata con uno sfondo solo: resta quello di muOS");
    empty_state_hide();
    esito(ora_c_e("muxshot"), "schermata con uno sfondo solo, arrivano le voci: resta quello di muOS");
    sfondo_di("muxlaunch/explore");
    load_wallpaper(schermo_ora, NULL, parete_ora, 0);
    esito(ora_c_e("muxlaunch/explore"), "sfondo di una voce del menu: non si tocca");
    sfondo_di("muxsearch");
    for (voce = 0; voce < 3; voce++) load_wallpaper(schermo_ora, NULL, parete_ora, 0), esito(ora_c_e("muxsearch/lookup"), "Search, voce di sopra: scheda");
    load_wallpaper(schermo_ora, NULL, parete_ora, 0); /* voce 3 */
    esito(ora_c_e("muxsearch"), "Search, gioco trovato: resta il posto per la copertina");
    voce = 0;
    snprintf(comando, sizeof(comando), "rmdir %s/image/scorrimento", tema_finto);
    if (system(comando)) esito(false, "tema di un altro");
    sfondo_di("muxcollect");
    load_wallpaper(schermo_ora, NULL, parete_ora, 0);
    esito(ora_c_e("muxcollect"), "tema di un altro: gli sfondi li sceglie muOS");
    vuoto = NULL;
    snprintf(comando, sizeof(comando), "rm -r %s", tema_finto);
    if (system(comando)) esito(false, "pulizia");
}

/* muOS tiene l'indirizzo della cornice anche a schermata chiusa e, riaperto il menu, toglie ciò che trova lì, come `mascot.c` nella 2612. */
static elemento_t *ricordata, *prossima_cornice;
static void (*alla_fine)(segnale_t *);
static void m_via_mascotte(void) {
    if (ricordata && m_exists(ricordata)) di(ricordata)->tolto = true;
    ricordata = NULL;
}
static void m_segui(elemento_t *s, elemento_t *c) { (void) s, (void) c; m_via_mascotte(); ricordata = prossima_cornice; }
static void m_ascolta(elemento_t *e, int quale, void (*g)(segnale_t *), void *d) {
    (void) e, (void) d;
    if (quale == SEGNALE_TOLTO) alla_fine = g;
}
static void prova_ritorno(void) {
    falso_t menu = {0}, menu_di_nuovo = {0}, cella = {0}, posto = {0}, altra = {0};
    elemento_t *niente = NULL, *primo = (elemento_t *) &menu, *secondo = (elemento_t *) &menu_di_nuovo;
    mu.segui = m_segui, mu.via_mascotte = m_via_mascotte, mu.mux_listen = m_ascolta, mu.ui_pnl_grid = &niente;
    for (int giro = 0; giro < 2; giro++) { /* il secondo con la schermata nuova allo stesso indirizzo di quella chiusa */
        posto = (falso_t) {0}, alla_fine = NULL, prossima_cornice = (elemento_t *) &posto;
        mascot_follow(primo, (elemento_t *) &cella);
        mascot_follow(primo, (elemento_t *) &cella);
        esito(alla_fine != NULL, "la libreria segue la chiusura del menu");
        if (alla_fine) alla_fine(&(segnale_t) {.elemento = primo});
        posto = (falso_t) {0}, prossima_cornice = (elemento_t *) &altra; /* lì ora c'è la cella scelta della schermata nuova */
        mascot_follow(giro ? primo : secondo, (elemento_t *) &posto);
        esito(!posto.tolto, "tornando al menu nessun elemento nuovo viene tolto al posto della vecchia cornice");
        if (alla_fine) alla_fine(&(segnale_t) {.elemento = giro ? primo : secondo});
    }
    mu.mux_listen = m_listen;
}

/* Fascia dei messaggi e margine di Storage Space, con le misure vere di «Catalogo» sullo schermo 720x480. */
static falso_t fascia_finta;
static valore_t m_misura(const elemento_t *e, uint32_t q, int p) { (void) q; return (valore_t) {.numero = di(e)->misure[p]}; }
static void m_metti_misura(elemento_t *e, int p, valore_t v, uint32_t q) { (void) q; di(e)->misure[p] = v.numero; }
static int32_t m_720(void) { return 720; }
static int32_t m_480(void) { return 480; }
static void m_guarda(elemento_t *e) { (void) e; }
static elemento_t *m_fascia(const void *t, const void *c, elemento_t **s) {
    (void) t, (void) c, (void) s;
    fascia_finta.misure[LARGHEZZA] = 720 - 25, fascia_finta.misure[Y] = -40 - 5, fascia_finta.misure[SPOSTA_Y] = 0;
    return (elemento_t *) &fascia_finta;
}

static void prova_misure(void) {
    char base[] = "/tmp/prova-figura-XXXXXX", comando[4096];
    if (!mkdtemp(base)) return esito(false, "cartella di prova");
    falso_t elenco = {.misure = {[MARGINE_SINISTRO] = 17, [Y] = 48, [ALTEZZA] = 9 * 43}};
    elemento_t *elenco_ora = (elemento_t *) &elenco;
    const char *base_ora = base;
    mu.mux_get_look = m_misura, mu.mux_set_look = m_metti_misura, mu.mux_screen_width = m_720, mu.mux_screen_height = m_480;
    mu.fai_messaggio = m_fascia, mu.guarda_lista = m_guarda, mu.ui_pnl_content = &elenco_ora;
    mu.theme_base = &base_ora, mu.mux_dim = "720x480/", mu.pronto = true;

    build_message_panel(NULL, NULL, NULL);
    esito(fascia_finta.misure[LARGHEZZA] == 695 && !fascia_finta.misure[SPOSTA_Y], "messaggio con un altro tema: come muOS");
    snprintf(comando, sizeof(comando), "mkdir -p %s/720x480/image/scorrimento", base);
    if (system(comando)) return esito(false, "cartella di prova");
    build_message_panel(NULL, NULL, NULL);
    /* La cornice va da 14 a 706 e finisce a 438 (X0, X1 e Y1 di catalogo.py) */
    esito((720 - fascia_finta.misure[LARGHEZZA]) / 2 == 14 && fascia_finta.misure[LARGHEZZA] == 706 - 14, "messaggio largo quanto la cornice");
    esito(480 - 45 + fascia_finta.misure[SPOSTA_Y] == 438, "messaggio fino al filo in basso");
    mu.mux_module = "muxconfig";
    nav_watch_list_overflow(elenco_ora);
    esito(elenco.misure[MARGINE_DESTRO] == 0, "elenco qualunque: margini di muOS");
    mu.mux_module = "muxspace";
    nav_watch_list_overflow(elenco_ora);
    esito(elenco.misure[MARGINE_DESTRO] == 17, "Storage Space: barre larghe quanto le righe");
    s.pannello = NULL;
    snprintf(comando, sizeof(comando), "rm -r %s", base);
    if (system(comando)) esito(false, "pulizia");
}

/* Foto dei salvataggi: catture finte con le bande nere, la scheda e le scritte del tema finte, e la scheda riletta dal file che riceve muOS. */
enum { SW = 286, SH = 393, POSTO_W = 280, POSTO_H = 311, RIGA_H = 38 };
static const uint32_t C_FILO = 0xff202020, C_FOGLIO = 0xffe0e0e0;
static richiesta_t arrivata;
static char arrivato[1024];
static const char *foto_finta;
static const punti_t *punti_foto, *punti_tema, *punti_scritte, *punti_tempi;
static uint32_t scheda_letta[SH][SW];

static bool m_apri_foto(lettura_t *l, const void *fonte) {
    const punti_t *p = strcmp(fonte, foto_finta) == 0 ? punti_foto : strstr(fonte, "/salvataggio-scritte.png") ? punti_scritte
                       : strstr(fonte, "/tempi.png") ? punti_tempi : punti_tema;
    *l = (lettura_t) {.fonte = fonte, .dati = p->dati, .formato = p->formato, .larga = p->larga, .alta = p->alta};
    aperti++;
    return true;
}
static void m_carica_figura(elemento_t *e, const richiesta_t *r) {
    (void) e;
    arrivata = *r;
    snprintf(arrivato, sizeof(arrivato), "%s", r->percorso);
}
static int m_trova_foto(const char *contenuto, const int dove, char *foto, const size_t lunga) {
    snprintf(foto, lunga, "%s", foto_finta);
    return contenuto && dove == 2;
}
static uint32_t m_gioco(const char *contenuto) { return (uint32_t) strlen(contenuto); }
static int m_attivita(const uint32_t gioco, attivita_t *a) {
    *a = (attivita_t) {.secondi = 84776, .partite = 26};
    return gioco == strlen("ROMS/gb/Tetris.zip");
}

/* Il gioco va dal rosso scuro al chiaro verso destra e dal verde scuro al chiaro verso il basso: da un punto si capisce da dove viene. */
static punti_t *cattura(const int w, const int h, const rettangolo_t gioco) {
    punti_t *p = m_bitmap(w, h, 2);
    for (int y = 0; y < h; y++)
        for (int x = 0; x < w; x++) {
            const bool dentro = x >= gioco.sinistra && x <= gioco.destra && y >= gioco.alto && y <= gioco.basso;
            const double u = (x + .5 - gioco.sinistra) / (gioco.destra - gioco.sinistra + 1), v = (y + .5 - gioco.alto) / (gioco.basso - gioco.alto + 1);
            ((uint32_t *) p->dati)[y * w + x] = 0xff000000 | (dentro ? (uint32_t) (255 * u) << 16 | (uint32_t) (255 * v) << 8 | 128 : 0);
        }
    return p;
}
static punti_t *scheda_vuota(void) {
    punti_t *p = m_bitmap(SW, SH, 2);
    for (int y = 0; y < SH; y++)
        for (int x = 0; x < SW; x++) {
            const bool contorno = x < 3 || y < 3 || x >= SW - 3 || y >= SH - 3, sotto = y >= 3 + POSTO_H;
            ((uint32_t *) p->dati)[y * SW + x] = contorno || (sotto && y < 6 + POSTO_H) ? C_FILO : sotto ? C_FOGLIO : x == 3 ? 0x05202020 : 0;
        }
    return p;
}
/* Ogni scritta è un rettangolo di un suo grigio: 24 mezzi punti di stacco, poi 4, 6, 8, 10 o 12 di larghezza. */
static int larga_scritta(const int i) { return 4 + 2 * (i % 5); }
static uint32_t colore_scritta(const int i) { return 0xff000000 | (uint32_t) (i + 1) * 0x060606; }
static punti_t *scritte_finte(const int quante) {
    punti_t *p = m_bitmap(600, 2 * RIGA_H, 2);
    uint32_t *q = (uint32_t *) p->dati;
    memset(q, 0, 600 * 2 * RIGA_H * 4);
    for (int i = 0, x = 24; i < quante; x += larga_scritta(i) + 4, i++) {
        q[x] = q[x + larga_scritta(i)] = 0xff000000;
        for (int y = 20; y < 60; y++)
            for (int k = 0; k < larga_scritta(i); k++) q[y * 600 + x + k] = colore_scritta(i);
    }
    return p;
}

static bool leggi_scheda(void) {
    uint8_t testa[122];
    FILE *file = fopen(arrivato, "rb");
    if (!file) return false;
    const bool letta = fread(testa, sizeof(testa), 1, file) == 1 && fread(scheda_letta, sizeof(scheda_letta), 1, file) == 1 && fgetc(file) == EOF;
    fclose(file);
    return letta && memcmp(testa, "BM", 2) == 0;
}
/* Il gioco di `gw` × `gh` riempie il posto della figura, centrato, senza un punto vuoto e senza bande; il resto della scheda è quello del tema. */
static bool foto_giusta(const int gw, const int gh) {
    const double k = fmax((double) POSTO_W / gw, (double) POSTO_H / gh);
    for (int y = 0; y < SH; y++)
        for (int x = 0; x < SW; x++) {
            const uint32_t c = scheda_letta[y][x];
            const int fx = x - 3, fy = y - 3;
            if (fx < 0 || fx >= POSTO_W || fy < 0 || fy >= POSTO_H) {
                if (y < 6 + POSTO_H || fx < 0 || fx >= POSTO_W || y >= SH - 3 ? c != C_FILO : c >> 24 != 255) return false;
                continue;
            }
            const double u = .5 + (fx + .5 - POSTO_W / 2.) / k / gw, v = .5 + (fy + .5 - POSTO_H / 2.) / k / gh;
            const int velo = x == 3 ? 6 : 2; /* accanto al filo il tema ha lasciato un velo */
            if (c >> 24 == 255 && abs((int) (c >> 16 & 255) - (int) (255 * u)) <= velo && abs((int) (c >> 8 & 255) - (int) (255 * v)) <= velo
                && abs((int) (c & 255) - 128) <= velo)
                continue;
            printf("      punto (%d,%d): %08x, atteso rosso %.0f verde %.0f\n", x, y, c, 255 * u, 255 * v);
            return false;
        }
    return true;
}
/* Le scritte di una riga, da sinistra a destra, lette dai loro colori. */
static bool riga_giusta(const int riga, const int *attese, const int quante, const int prima_a_destra) {
    int larghe = 0;
    for (int i = prima_a_destra; i < quante; i++) larghe += larga_scritta(attese[i]) / 2;
    const int y = SH - 3 - (2 - riga) * RIGA_H + 20;
    for (int i = 0, x = 3 + 12; i < quante; i++) {
        if (i == prima_a_destra) x = SW - 3 - 12 - larghe;
        for (int k = 0; k < larga_scritta(attese[i]) / 2; k++, x++)
            if (scheda_letta[y][x] != colore_scritta(attese[i])) return false;
        if ((i + 1 == prima_a_destra || i + 1 == quante) && scheda_letta[y][x] != C_FOGLIO) return false;
    }
    return true;
}
static const char *a_parole(const frase_t frase) {
    static const char *nomi[SCRITTE] = {"Last save", "Played", "Launches", "Taken", "Size", "0", "1", "2", "3", "4", "5", "6", "7", "8", "9", ":", ",", " ", " h", " min", "–", " × ",
                                        "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"};
    static char parole[128];
    *parole = 0;
    for (int i = 0; i < frase.quante; i++) strcat(parole, nomi[frase.quali[i]]);
    return parole;
}
static int schede_scritte(void) {
    int quante = 0;
    DIR *cartella = opendir(DOVE_FOTO);
    for (const struct dirent *voce; (voce = readdir(cartella));) quante += strncmp(voce->d_name, NOME_FOTO, strlen(NOME_FOTO)) == 0;
    closedir(cartella);
    return quante;
}

static void prova_foto(void) {
    char comando[4096], foto[1024], trovata[1024];
    char base[] = "/tmp/prova-figura-XXXXXX";
    if (!mkdtemp(base)) return esito(false, "cartella di prova");
    const char *base_ora = base;
    snprintf(comando, sizeof(comando), "rm -rf %s && mkdir -p %s && touch %s/%s99.bmp && cd %s && mkdir -p 720x480/image/scorrimento state/gb/Tetris && "
             "touch 720x480/image/scorrimento/salvataggio.png 720x480/image/scorrimento/salvataggio-scritte.png && "
             "TZ=UTC touch -d \"$(date +%%Y)-01-02 03:04:05\" state/gb/Tetris/a.png", DOVE_FOTO, DOVE_FOTO, DOVE_FOTO, NOME_FOTO, base);
    if (system(comando)) return esito(false, "cartella di prova");
    setenv("TZ", "UTC", 1);
    tzset();
    snprintf(foto, sizeof(foto), "%s/state/gb/Tetris/a.png", base);
    foto_finta = foto;
    mu.theme_base = &base_ora, mu.mux_dim = "720x480/", mu.pronto = true;
    mu.mux_image_open = m_apri_foto, mu.carica_figura = m_carica_figura, mu.mux_image_forget = m_forget;
    mu.trova_foto = m_trova_foto, mu.activity_key_hash = m_gioco, mu.activity_summary_read = m_attivita;
    punti_t *vuota_del_tema = scheda_vuota(), *scritte = scritte_finte(SCRITTE);
    punti_tema = vuota_del_tema, punti_scritte = scritte;
    const richiesta_t chiesta = {.percorso = foto, .ancora = 6, .larga = 302, .alta = 165, .margini = {14, 14, 14, 14}};

    const time_t capodanno = 1798679051; /* 31 dicembre 2026, 01:04:11 */
    esito(strcmp(a_parole(scrivi_data(capodanno, capodanno + 600)), "31 Dec, 01:04") == 0, "data di quest'anno, con l'ora");
    esito(strcmp(a_parole(scrivi_data(capodanno, capodanno + 86400)), "31 Dec 2026") == 0, "data di un altro anno");
    static const struct { size_t secondi; const char *atteso; } durate[] = {
        {0, "–"}, {5, "1 min"}, {2831, "47 min"}, {3600, "1 h"}, {84776, "23 h 32 min"}, {360060, "100 h 1 min"},
    };
    for (size_t i = 0; i < sizeof(durate) / sizeof(*durate); i++) {
        char che[64];
        snprintf(che, sizeof(che), "tempo di gioco: %s", durate[i].atteso);
        esito(strcmp(a_parole(scrivi_durata(durate[i].secondi)), durate[i].atteso) == 0, che);
    }

    punti_t *p = cattura(720, 480, (rettangolo_t) {40, 0, 679, 479});
    punti_foto = p;
    snprintf(arrivato, sizeof(arrivato), "-");
    update_image(f_immagine, &chiesta);
    esito(strcmp(arrivato, foto) == 0 && arrivata.larga == 302, "una figura che muOS non ha cercato tra i salvataggi: come muOS");
    esito(resolve_save_screenshot("ROMS/gb/Tetris.zip", 2, trovata, sizeof(trovata)) == 1 && strcmp(trovata, foto) == 0, "muOS trova la foto come prima");

    static const struct { const char *che; int larga, alta; rettangolo_t gioco; } casi[] = {
        {"GBA, tutto lo schermo", 720, 480, {0, 0, 719, 479}},
        {"4:3, via le bande ai lati", 720, 480, {40, 0, 679, 479}},
        {"Game Boy, via le bande intorno", 720, 480, {120, 24, 599, 455}},
        {"verticale da sala giochi: tagliato sopra e sotto", 720, 480, {180, 0, 539, 479}},
        {"GBA su uno schermo quadrato", 720, 720, {0, 120, 719, 599}},
        {"PSP, il più largo", 720, 480, {0, 36, 719, 443}},
        {"foto piccola, da ingrandire", 240, 160, {0, 0, 239, 159}},
    };
    for (size_t i = 0; i < sizeof(casi) / sizeof(*casi); i++) {
        punti_t *q = cattura(casi[i].larga, casi[i].alta, casi[i].gioco);
        punti_foto = q;
        memset(tenute, 0, sizeof(tenute));
        update_image(f_immagine, &chiesta);
        esito(leggi_scheda() && foto_giusta(casi[i].gioco.destra - casi[i].gioco.sinistra + 1, casi[i].gioco.basso - casi[i].gioco.alto + 1)
              && !arrivata.larga && !arrivata.alta && arrivata.ancora == 6 && arrivata.margini[3] == 14, casi[i].che);
        m_libera(q);
    }
    enum { C = CIFRE };
    const int prima_riga[] = {SALVATO, C + 2, SPAZIO, MESI, VIRGOLA, SPAZIO, C, C + 3, DUE_PUNTI, C, C + 4};
    const int seconda_riga[] = {GIOCATO, C + 2, C + 3, ORE, SPAZIO, C + 3, C + 2, MINUTI};
    esito(riga_giusta(0, prima_riga, 11, 1), "prima riga: «Last save» a sinistra, la data della foto a destra");
    esito(riga_giusta(1, seconda_riga, 8, 1), "seconda riga: «Played» a sinistra, il tempo del gioco a destra");

    punti_t *logo = cattura(720, 480, (rettangolo_t) {300, 220, 419, 259});
    lettura_t l = {.dati = logo->dati, .larga = 720, .alta = 480};
    rettangolo_t r = senza_bande(&l);
    esito(r.sinistra == 40 && r.destra == 679 && r.alto == 0 && r.basso == 479, "schermata nera con un logo: si tolgono solo le bande di un 4:3");
    m_libera(logo);
    punti_t *nera = cattura(720, 480, (rettangolo_t) {-1, -1, -2, -2});
    l.dati = nera->dati;
    r = senza_bande(&l);
    esito(r.sinistra == 40 && r.basso == 479, "schermata tutta nera: uguale");
    m_libera(nera);

    if (system("rm -f " DOVE_FOTO "/*")) esito(false, "pulizia");
    memset(tenute, 0, sizeof(tenute));
    foto_fatte = 0, foto_buttate = false;
    punti_foto = p;
    snprintf(comando, sizeof(comando), "touch %s/%s99.bmp", DOVE_FOTO, NOME_FOTO);
    if (system(comando)) esito(false, "file di un altro menu");
    update_image(f_immagine, &chiesta);
    esito(schede_scritte() == 1, "le schede di un menu chiuso si buttano");
    char prima[1024];
    snprintf(prima, sizeof(prima), "%s", arrivato);
    update_image(f_immagine, &chiesta);
    esito(strcmp(prima, arrivato) == 0 && foto_fatte == 1, "la stessa foto non si rifà");
    for (int i = 1; i < 30; i++) {
        snprintf(comando, sizeof(comando), "touch -d '%d hours ago' %s", i, foto);
        if (system(comando)) esito(false, "data della foto");
        update_image(f_immagine, &chiesta);
        if (i == 1) esito(strcmp(prima, arrivato) != 0, "salvato di nuovo: scheda nuova, con un altro nome");
    }
    esito(schede_scritte() == FOTO_TENUTE, "in memoria restano solo le ultime");
    m_libera(p);

    snprintf(arrivato, sizeof(arrivato), "-");
    update_image(NULL, &chiesta);
    esito(strcmp(arrivato, foto) == 0 && arrivata.larga == 302, "in un altro posto dello schermo: come muOS");
    const richiesta_t copertina = {.percorso = "/run/muos/storage/info/catalogue/state/box/a.png", .larga = 288, .alta = 390};
    update_image(f_immagine, &copertina);
    esito(strcmp(arrivato, copertina.percorso) == 0 && arrivata.larga == 288, "una copertina: come muOS");
    static const char *manca[] = {"salvataggio-scritte", "salvataggio"};
    for (int i = 0; i < 2; i++) {
        snprintf(comando, sizeof(comando), "rm %s/720x480/image/scorrimento/%s.png", base, manca[i]);
        if (system(comando)) esito(false, "tema senza una delle due immagini");
        memset(tenute, 0, sizeof(tenute));
        update_image(f_immagine, &chiesta);
        esito(strcmp(arrivato, foto) == 0 && arrivata.larga == 302 && arrivata.alta == 165, i ? "tema senza la scheda: come muOS" : "tema senza le scritte: come muOS");
    }
    esito(aperti == 0, "ogni immagine aperta si chiude");
    m_libera(vuota_del_tema);
    m_libera(scritte);
    snprintf(comando, sizeof(comando), "rm -r %s %s", base, DOVE_FOTO);
    if (system(comando)) esito(false, "pulizia");
}

/* Le altre schermate a due schede: Activity Tracker, Screenshots, e le anteprime di Themes e simili. */
static int copertine, foto_mostrate, in_ordine;
static bool con_foto = true;
static richiesta_t chiesta_a_muos;
static void m_mostra_foto(const char *foto, elemento_t **finestre, int *iniziale) {
    (void) finestre, (void) iniziale;
    chiesta_a_muos.percorso = foto;
    foto_mostrate++;
    update_image(f_immagine, &chiesta_a_muos);
}
static void m_mostra_copertina(const char *t, char *c, char *n, elemento_t **f, int *i) { (void) t, (void) c, (void) n, (void) f, (void) i; copertine++; }
static char *m_cartella_di(const char *percorso) { (void) percorso; return NULL; }
static int m_trova_se_c_e(const char *contenuto, const int dove, char *foto, const size_t lunga) { return con_foto && m_trova_foto(contenuto, dove, foto, lunga); }
static bool nascosta;
static void m_togli_tratto(elemento_t *e, const uint32_t tratto) { if (e == f_immagine && tratto == NASCOSTO) nascosta = false; }
static void m_ordine(elemento_t *e, const int posto) { (void) e; in_ordine = posto; }
static elemento_t *m_padre(const elemento_t *e) { return (elemento_t *) di(e)->padre; }
static char *m_testo(const elemento_t *e) { return (char *) di(e)->testo; }
static void m_metti_testo(elemento_t *e, const char *testo) { di(e)->testo = strdup(testo); }
static bool m_misura_figura(const void *fonte, misure_t *m) {
    *m = strcmp(fonte, "/stretta.png") == 0 ? (misure_t) {.larga = 480, .alta = 480} : (misure_t) {.larga = 720, .alta = 480};
    if (strstr(fonte, "/muxactivity/")) *m = (misure_t) {.larga = 390, .alta = 43};
    return strcmp(fonte, "/manca.png") != 0;
}
/* Una riga larga 390 punti: il nome ne chiede quanti dice `testa`, il dato sta dove comincia quello che resta. */
static void m_disponi(const elemento_t *riga) {
    for (int i = 0; i < 4 && di(riga)->figli[i]; i++) {
        falso_t *e = di(riga)->figli[i];
        int32_t larga = e->misure[LARGHEZZA];
        if (larga == QUANTO_SERVE) larga = (int32_t) strlen(e->testo) * 12;
        if (e->misure[LARGHEZZA_MASSIMA] && larga > e->misure[LARGHEZZA_MASSIMA]) larga = e->misure[LARGHEZZA_MASSIMA];
        e->posto = (rettangolo_t) {0, 0, larga - 1, 42};
    }
    di(riga)->posto = (rettangolo_t) {0, 0, di(riga)->misure[LARGHEZZA] - 1, 42};
}

static void prova_schermate(void) {
    char comando[4096], foto[1024], base[] = "/tmp/prova-figura-XXXXXX", che[128];
    if (!mkdtemp(base)) return esito(false, "cartella di prova");
    const char *base_ora = base;
    snprintf(foto, sizeof(foto), "%s/a.png", base);
    snprintf(comando, sizeof(comando), "mkdir -p %s %s/720x480/image/scorrimento && cd %s/720x480/image/scorrimento && touch {salvataggio,salvataggio-scritte}.png && touch %s",
             DOVE_FOTO, base, base, foto);
    char bash[4200];
    snprintf(bash, sizeof(bash), "bash -c '%s'", comando);
    if (system(bash)) return esito(false, "cartella di prova");
    falso_t elenco = {.misure = {[MARGINE_SINISTRO] = 17}}, schermata = {0}, tutto = {.padre = &schermata}, parete = {0};
    falso_t testo = {0}, figura_riga = {0}, riga = {.figli = {&testo, &figura_riga}, .padre = &elenco};
    elemento_t *elenco_ora = (elemento_t *) &elenco, *schermo_ora = (elemento_t *) &schermata, *parete_ora = (elemento_t *) &parete;
    elemento_t *e_figura = (elemento_t *) &figura_riga, *e_tutto = (elemento_t *) &tutto;
    testo.padre = figura_riga.padre = &riga;
    FIGLI((elemento_t *) &riga) = 2;
    mu.ui_pnl_content = &elenco_ora, mu.ui_screen = &schermo_ora, mu.ui_img_wall = &parete_ora, mu.theme_base = &base_ora, mu.mux_dim = "720x480/";
    mu.mostra_foto = m_mostra_foto, mu.mostra_copertina = m_mostra_copertina, mu.cartella_di = m_cartella_di, mu.trova_foto = m_trova_se_c_e;
    mu.metti_in_ordine = m_ordine, mu.mux_get_parent = m_padre, mu.mux_text_get = m_testo, mu.mux_text_set = m_metti_testo;
    mu.mux_image_probe = m_misura_figura, mu.mux_layout_now = m_disponi, mu.metti_figura = m_metti, mu.mux_image_get = m_get;
    mu.mux_get_look = m_misura, mu.mux_set_look = m_metti_misura;
    punti_t *vuota_del_tema = scheda_vuota(), *scritte = scritte_finte(SCRITTE), *tempi = scritte_finte(SCRITTE_BREVI), *p = cattura(720, 480, (rettangolo_t) {0, 0, 719, 479});
    punti_tema = vuota_del_tema, punti_scritte = scritte, punti_tempi = tempi, punti_foto = p, foto_finta = foto;
    chiesta_a_muos = (richiesta_t) {.ancora = 6, .larga = 302, .alta = 165, .margini = {14, 14, 14, 14}};
    memset(tenute, 0, sizeof(tenute));

    static const struct { const char *scritto, *breve, *titolo; } righe[] = {
        {"[23h 32m] Tetris", "23h", "Tetris"}, {"[1d 3h 32m] Tetris", "27h", "Tetris"}, {"[47m] [Prova] 2", "47m", "[Prova] 2"}, {"[0m] A", "0m", "A"},
        {"[14] Tetris", "14", "Tetris"}, {"[2d] Tetris", "48h", "Tetris"}, {"Tetris", NULL, NULL}, {"[Prova] Tetris", NULL, NULL}, {"[5x] Tetris", NULL, NULL}, {"[12", NULL, NULL}, {"", NULL, NULL},
    };
    for (size_t i = 0; i < sizeof(righe) / sizeof(*righe); i++) {
        char breve[16] = "";
        const char *titolo = in_breve(righe[i].scritto, breve, sizeof(breve));
        snprintf(che, sizeof(che), "tempo in breve: «%s» → «%s»", righe[i].scritto, righe[i].breve ? righe[i].breve : "resta com'è");
        esito(righe[i].breve ? titolo && strcmp(titolo, righe[i].titolo) == 0 && strcmp(breve, righe[i].breve) == 0 : !titolo, che);
    }

    /* Un tema di prima: tutto come muOS */
    static const char glifo[] = "/tema/glyph/muxactivity/rom.png";
    char *nessuno = NULL;
    mu.mux_module = "muxactivity", testo.testo = "[23h 32m] Tetris", copertine = foto_mostrate = 0;
    mux_image_set(e_figura, glifo);
    get_content_path("ROMS/gb/Tetris.zip");
    render_image_refresh("box", nessuno, nessuno, NULL, NULL);
    esito(figura_riga.fonte == glifo && strcmp(testo.testo, "[23h 32m] Tetris") == 0 && copertine == 1 && !foto_mostrate, "Activity Tracker con un tema senza tempi.png: come muOS");
    snprintf(comando, sizeof(comando), "touch %s/720x480/image/scorrimento/tempi.png", base);
    if (system(comando)) esito(false, "cartella di prova");

    riga.misure[LARGHEZZA] = 404;
    mux_image_set(e_figura, glifo);
    snprintf(arrivato, sizeof(arrivato), "%s", (const char *) figura_riga.fonte);
    esito(strcmp(testo.testo, "Tetris") == 0 && strncmp(arrivato, DOVE_FOTO "/" NOME_FOTO, strlen(DOVE_FOTO "/" NOME_FOTO)) == 0, "Activity Tracker: nella riga il titolo, il tempo nella figura");
    static uint32_t riga_letta[43][390];
    FILE *file = fopen(arrivato, "rb");
    bool giusta = file && fseek(file, 122, SEEK_SET) == 0 && fread(riga_letta, sizeof(riga_letta), 1, file) == 1 && fgetc(file) == EOF;
    if (file) fclose(file);
    const int cifre[] = {2, 3, ORE_BREVI};
    int x = 390 - 12, pieni = 0, attesi = 0;
    for (int i = 2; i >= 0; i--)
        for (int k = 0; k < larga_scritta(cifre[i]) / 2; k++) giusta &= riga_letta[(43 - RIGA_H) / 2 + 20][--x] == colore_scritta(cifre[i]), attesi++;
    for (int i = 0; i < 390; i++) pieni += riga_letta[(43 - RIGA_H) / 2 + 20][i] >> 24 != 0;
    esito(giusta && pieni == attesi, "il tempo è in fondo alla riga, a 12 punti dal bordo, e il resto è vuoto");
    esito(testo.misure[MARGINE_DESTRO] == (2 * 24 + 2 * larga_scritta(8) + larga_scritta(MINUTI_BREVI)) / 2, "al titolo resta il posto fino al tempo più lungo tra quelli comuni");
    mux_image_set(e_figura, glifo);
    esito(strcmp(figura_riga.fonte, arrivato) == 0 && strcmp(testo.testo, "Tetris") == 0 && riga.misure[LARGHEZZA] == 404, "la stessa riga ridisegnata non cambia");
    testo.testo = "[47m] Zelda";
    mux_image_set(e_figura, glifo);
    esito(strcmp(figura_riga.fonte, arrivato) != 0 && strcmp(testo.testo, "Zelda") == 0 && riga.misure[LARGHEZZA] == 404, "la riga riusata per un altro gioco prende il suo tempo");

    get_content_path("ROMS/gb/Tetris.zip");
    render_image_refresh("box", nessuno, nessuno, NULL, NULL);
    enum { C = CIFRE };
    const int giocato[] = {GIOCATO, C + 2, C + 3, ORE, SPAZIO, C + 3, C + 2, MINUTI}, avvii[] = {AVVII, C + 2, C + 6};
    esito(foto_mostrate == 1 && copertine == 1 && leggi_scheda() && foto_giusta(720, 480) && riga_giusta(0, giocato, 8, 1) && riga_giusta(1, avvii, 3, 1),
          "a destra la foto del salvataggio con il tempo di gioco e gli avvii");
    con_foto = false;
    render_image_refresh("box", nessuno, nessuno, NULL, NULL);
    esito(copertine == 2, "un gioco senza salvataggi: la copertina");
    con_foto = true;
    mu.mux_module = "muxhistory";
    render_image_refresh("box", nessuno, nessuno, NULL, NULL);
    esito(copertine == 3 && foto_mostrate == 1, "in History sceglie muOS");
    char trovata[1024];
    resolve_save_screenshot("ROMS/gb/Tetris.zip", 2, trovata, sizeof(trovata));
    m_mostra_foto(foto, NULL, NULL);
    esito(leggi_scheda() && riga_giusta(1, giocato, 8, 1) && !riga_giusta(0, giocato, 8, 1), "la stessa foto in History ha le sue righe");

    /* I dettagli di un gioco */
    char breve[32], attesa[32];
    const time_t adesso = time(NULL);
    snprintf(attesa, sizeof(attesa), "%d-12-20 21:04", localtime(&adesso)->tm_year + 1900);
    esito(data_in_breve(attesa, breve, sizeof(breve)) && strcmp(breve, "20 Dec, 21:04") == 0, "data di quest'anno in breve");
    esito(data_in_breve("2024-02-03 01:02", breve, sizeof(breve)) && strcmp(breve, "3 Feb 2024") == 0, "data di un altro anno in breve");
    esito(!data_in_breve("23h 32m", breve, sizeof(breve)) && !data_in_breve("2026-13-01 00:00", breve, sizeof(breve)) && !data_in_breve(NULL, breve, sizeof(breve)), "il resto non è una data");
    falso_t nome = {.testo = "Last Played"}, dato = {.testo = "2024-02-03 01:02"}, dettaglio = {.figli = {&nome, &dato}, .misure = {[LARGHEZZA] = 390}};
    mu.mux_module = "muxactdetail", mu.mux_clear_trait = m_togli_tratto, nascosta = true;
    adjust_label_value_width((elemento_t *) &dettaglio, (elemento_t *) &nome, (elemento_t *) &dato);
    esito(strcmp(dato.testo, "3 Feb 2024") == 0 && dato.misure[LARGHEZZA] == 390 - 11 * 12 - TRA_NOME_E_DATO && dettaglio.misure[LARGHEZZA] == 390, "dettagli: al dato resta quello che il nome non usa");
    esito(!nascosta, "dettagli: la scheda del gioco resta a destra");
    nome.testo = "Un nome lunghissimo che non ci sta";
    adjust_label_value_width((elemento_t *) &dettaglio, (elemento_t *) &nome, (elemento_t *) &dato);
    esito(dato.misure[LARGHEZZA] == 390 - 390 * 3 / 4 - TRA_NOME_E_DATO, "dettagli: il nome non prende più di tre quarti");
    mu.mux_module = "muxactglobal";
    adjust_label_value_width((elemento_t *) &dettaglio, (elemento_t *) &nome, (elemento_t *) &dato);
    esito(dettaglio.misure[LARGHEZZA] == 720 - 2 * 17, "riepilogo: a tutta larghezza");

    /* Screenshots */
    mu.mux_module = "muxshot", foto_mostrate = 0;
    mux_image_set(e_tutto, foto);
    enum { P = PER };
    const int misura[] = {GRANDE, C + 7, C + 2, C, P, C + 4, C + 8, C}, scattata[] = {SCATTATO};
    esito(tutto.fonte == mu.ui_img_blank && foto_mostrate == 1 && leggi_scheda() && foto_giusta(720, 480), "Screenshots: la foto va nella scheda, non sotto l'elenco");
    esito(riga_giusta(0, scattata, 1, 1) && riga_giusta(1, misura, 8, 1), "Screenshots: quando è stata scattata e quanto è grande");
    esito(arrivata.ancora == A_DESTRA && arrivata.margini[1] == 14 && !arrivata.margini[3], "Screenshots: scheda a destra, dove sono le altre");
    mux_set_order(e_tutto, -1);
    esito(strcmp(tutto.fonte, foto) == 0 && in_ordine == -1, "Screenshots, con A: la foto intera");
    mux_set_order(e_tutto, 0);
    esito(tutto.fonte == mu.ui_img_blank && in_ordine == 0, "Screenshots, con B: di nuovo l'elenco");
    mux_image_set(parete_ora, foto);
    esito(strcmp(parete.fonte, foto) == 0, "Screenshots: lo sfondo resta suo");

    /* Themes, Theme Downloader e Boot Logo */
    mu.mux_module = "muxtheme";
    richiesta_t anteprima = {.percorso = "/larga.png", .ancora = 6, .larga = 320, .alta = 200, .margini = {4, 20, 5, 6}};
    update_image(f_immagine, &anteprima);
    esito(arrivata.ancora == A_DESTRA && arrivata.margini[1] == 20 + (320 - 300) / 2 && !arrivata.margini[3], "anteprima di un tema: in mezzo al suo riquadro");
    anteprima.percorso = "/stretta.png";
    update_image(f_immagine, &anteprima);
    esito(arrivata.margini[1] == 20 + (320 - 200) / 2, "anteprima quadrata: in mezzo anche lei");
    anteprima.percorso = "/manca.png";
    update_image(f_immagine, &anteprima);
    esito(arrivata.ancora == 6 && arrivata.margini[1] == 20, "anteprima che manca: come muOS");
    mu.mux_module = "muxconfig", anteprima.percorso = "/larga.png";
    update_image(f_immagine, &anteprima);
    esito(arrivata.ancora == 6, "in un'altra schermata: come muOS");

    esito(aperti == 1, "resta aperta solo la striscia dei tempi");
    aperti = 0;
    m_libera(vuota_del_tema), m_libera(scritte), m_libera(tempi), m_libera(p);
    snprintf(comando, sizeof(comando), "rm -r %s %s", base, DOVE_FOTO);
    if (system(comando)) esito(false, "pulizia");
}

static bool mostra(const punti_t *p) {
    disegna_tutto();
    for (int y = 0; y < H; y++)
        for (int x = 0; x < W; x++)
            if (schermo[y][x] != atteso_di(p, x - SX, y - SY)) return false;
    return true;
}
static void cambia(const punti_t *p, const int verso) { /* come muOS quando il caricamento è finito */
    if (verso) f.verso = verso;
    static int quale;
    if (da_file) file_finti[quale ^= 1].punti = p;
    mux_image_set(f_immagine, da_file ? (const void *) file_finti[quale].nome : p ? p : &vuota_finta);
}
/* Tutto il movimento da una scheda all'altra; i pezzi attesi sono dati a mano, in coordinate della scheda. */
static void prova(const char *che, const punti_t *a, const punti_t *b, const int verso, const rettangolo_t *pezzi, const int quanti) {
    ora += 1000;
    cambia(b, verso);
    bool bene = true;
    int fotogrammi = 0;
    int32_t ultimo = -1;
    for (int quota = 0; quota <= INTERO; quota += 64) {
        disegna_tutto();
        if (quota) avanza(&figura, quota), disegna_tutto();
        const int32_t ancora = figura.quota >= INTERO ? 0 : verso * (INTERO - figura.quota);
        fotogrammi++;
        bene &= ultimo < 0 || abs(ancora) <= ultimo;
        ultimo = abs(ancora);
        for (int y = 0; y < H && bene; y++)
            for (int x = 0; x < W && bene; x++) {
                const int sx = x - SX, sy = y - SY;
                uint32_t v = atteso_di(b, sx, sy);
                for (int i = 0; i < quanti; i++) {
                    const rettangolo_t *q = &pezzi[i];
                    if (sx < q->sinistra || sx > q->destra || sy < q->alto || sy > q->basso) continue;
                    const int alto = q->basso - q->alto + 1;
                    const int e = (int) ((ancora * alto + (ancora < 0 ? -INTERO / 2 : INTERO / 2)) / INTERO);
                    const int r = sy - e; /* la riga della nuova che cade qui */
                    v = r >= q->alto && r <= q->basso ? atteso_di(b, sx, r) : atteso_di(a, sx, r + verso * alto);
                }
                if (!simili(schermo[y][x], v)) {
                    printf("      quota %d, punto (%d,%d): %08x invece di %08x\n", quota, sx, sy, schermo[y][x], v);
                    bene = false;
                }
            }
    }
    printf("      %d pezzi, %d fotogrammi\n", f.quanti_pezzi, fotogrammi);
    esito(bene && f.quanti_pezzi == quanti && mostra(b), che);
}

int main(void) {
#define M(nome, finta) mu.nome = finta
    M(mux_listen, m_listen); M(mux_exists, m_exists); M(mux_get_child, m_child); M(mux_get_rect, m_rect);
    M(layout_content, m_content); M(mux_get_look, m_look); M(mux_set_look, m_set_look); M(mux_get_shown_alpha, m_alpha);
    M(mux_repaint, m_repaint); M(mux_signal_painter, m_painter); M(mux_draw_item, m_draw); M(paint_narrow, m_narrow);
    M(paint_restore, m_restore); M(layout_shift, m_shift); M(layout_run, m_run); M(mux_box_new, m_new); M(mux_image_new, m_new);
    M(mux_remove, m_remove); M(mux_is_kind, m_kind); M(mux_image_get, m_get); M(mux_image_get_zoom, m_zoom);
    M(mux_image_set_zoom, m_set_zoom); M(mux_image_forget, m_forget); M(mux_image_open, m_apri); M(mux_image_close, m_chiudi); M(mux_clock, m_clock); M(mux_screen_width, m_larga);
    M(mux_motion_start, m_start); M(mux_motion_stop, m_stop); M(metti_figura, m_metti); M(mux_bitmap_new, m_bitmap);
    M(mux_bitmap_free, m_libera); M(mux_image_kind, un_tipo); M(ui_img_blank, &vuota_finta); M(grid_mode_enabled, &griglia_finta);
    M(ui_pnl_box, &f_pannello); M(ui_img_box, &f_immagine);
    static const char *nessun_tema = "";
    mu.mux_module = "", mu.theme_base = &nessun_tema;
    mu.pronto = true;
    pannello_finto.figli[0] = &immagine_finta;
    FIGLI(f_pannello) = 1;
    immagine_finta.posto = (rettangolo_t) {SX, SY, SX + LARGA - 1, SY + ALTA - 1};

    punti_t *a = fai((scheda_t) {160, 200, 1, 1, 1}), *b = fai((scheda_t) {160, 200, 2, 1, 1});
    punti_t *c = fai((scheda_t) {160, 200, 3, 2, 1}), *d = fai((scheda_t) {120, 230, 4, 2, 3}), *e = fai((scheda_t) {160, 200, 1, 1, 1});
    immagine_finta.fonte = a;
    segui_figura();
    esito(mostra(a) && figura.quota == INTERO, "la prima figura non si anima");

    const rettangolo_t interno = {23, 28, 176, 221}, casa = {20, 233, 69, 248}, intera = {0, 0, LARGA - 1, ALTA - 1};
    prova("stessa misura, scendendo: scorre solo l'interno", a, b, 1, &interno, 1);
    prova("salendo", b, a, -1, &interno, 1);
    cambia(b, 1); disegna_tutto(); avanza(&figura, INTERO);
    prova("cambia anche la casa, l'anno resta", b, c, 1, (rettangolo_t[]) {interno, casa}, 2);
    ora += 1000; cambia(a, -1); disegna_tutto(); avanza(&figura, INTERO);
    ora += 1000; cambia(e, 1);
    esito(mostra(e) && figura.quota == INTERO, "figura uguale in un altro file: ferma");
    prova("dalla figura al niente", e, NULL, 1, &intera, 1);
    prova("dal niente alla figura", NULL, a, 1, &intera, 1);

    punti_t *t1 = targa(1, 1, 1), *t2 = targa(2, 1, 3);
    ora += 1000; cambia(t1, 1); disegna_tutto(); avanza(&figura, INTERO);
    prova("targa delle console: ferme cornice, righe e scritte uguali", t1, t2, 1,
          (rettangolo_t[]) {{3, 3, LARGA - 4, 199}, {120, 212, 184, 227}}, 2);
    da_file = true;
    prova("muOS dà il percorso del file al posto dei punti: gli stessi pezzi", t2, t1, -1,
          (rettangolo_t[]) {{3, 3, LARGA - 4, 199}, {120, 212, 184, 227}}, 2);
    prova("e ancora, da un file all'altro", t1, t2, 1, (rettangolo_t[]) {{3, 3, LARGA - 4, 199}, {120, 212, 184, 227}}, 2);
    da_file = false;
    ora += 1000; cambia(a, 1); disegna_tutto(); avanza(&figura, INTERO);

    /* In attesa: muOS svuota e carica. La vecchia deve restare. */
    ora += 1000;
    f.in_arrivo = f.caricando = true; cambia(NULL, 1); f.caricando = false;
    esito(mostra(a) && mostra(a), "la vecchia resta finché la nuova non è pronta");
    cambia(d, 0); disegna_tutto();
    esito(figura.quota == 0 && f.da == INTERO, "poi parte il movimento");
    avanza(&figura, INTERO); esito(mostra(d), "e si ferma sulla nuova");

    /* Inversione a metà: la figura di prima torna indietro da dove è arrivata, senza salti. */
    ora += 1000; cambia(a, 1); disegna_tutto(); avanza(&figura, INTERO);
    ora += 1000; cambia(b, 1); disegna_tutto(); avanza(&figura, 400); disegna_tutto();
    uint32_t prima[H][W];
    memcpy(prima, schermo, sizeof(prima));
    ora += 80; cambia(a, -1); disegna_tutto();
    esito(memcmp(prima, schermo, sizeof(prima)) == 0, "verso invertito a metà: nessun salto");
    avanza(&figura, INTERO); esito(mostra(a), "e torna alla prima");

    /* Tasto tenuto: sei figure in fretta; niente buchi nell'interno, niente coda. */
    punti_t *tante[6];
    bool piene = true;
    for (int i = 0; i < 6; i++) {
        tante[i] = fai((scheda_t) {160, 200, 5 + i, 1, 1});
        ora += 50; cambia(tante[i], 1); disegna_tutto();
        for (int quota = 100; quota <= 500; quota += 100) {
            avanza(&figura, quota); disegna_tutto();
            for (int y = 28; y <= 221; y++) piene &= schermo[SY + y][SX + 100] != CARTA;
        }
    }
    esito(piene, "tasto tenuto: mai un vuoto");
    esito(abs(f.da) <= 2 * INTERO, "tasto tenuto: nessuna coda");
    avanza(&figura, INTERO); esito(mostra(tante[5]), "tasto tenuto: si ferma sull'ultima");

    segnale_t s = {.elemento = f_pannello};
    figura_tolta(&s);
    esito(vivi == 0 && bitmap_vive == 13 && aperti == 0, "chiusa la schermata non resta niente in memoria");
    prova_vuoti();
    prova_ritorno();
    prova_misure();
    prova_foto();
    prova_schermate();
    printf(falliti ? "%d prove fallite\n" : "tutte bene\n", falliti);
    return falliti != 0;
}
