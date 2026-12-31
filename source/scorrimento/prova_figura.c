/* Prova sul portatile della figura a destra, degli elenchi vuoti, dei messaggi e delle barre: un muOS finto che disegna in memoria, senza console.
 * Ogni fotogramma si confronta punto per punto con quello atteso, calcolato qui in un altro modo.
 *   prova_figura.sh */
#include "scorrimento.c"

enum { W = 320, H = 300, LARGA = 200, ALTA = 280, SX = 100, SY = 10 };

typedef struct falso {
    uint8_t testa[96]; /* child_count e state stanno qui dentro */
    rettangolo_t posto;
    const void *fonte;
    struct falso *figli[4];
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

/* Elenchi vuoti: un tema finto con lo sfondo di muxcollect e quello per quando è vuoto. */
static char sfondo[1024], tema_finto[] = "/tmp/prova-figura-XXXXXX", sfondo_di_muos[1024];
static void m_sfondo(elemento_t *e, const void *fonte) { (void) e; snprintf(sfondo, sizeof(sfondo), "%s", (const char *) fonte); }
static void m_carica(elemento_t *s, gruppo_t *g, elemento_t *i, int t) { (void) s, (void) g, (void) t; m_sfondo(i, sfondo_di_muos); }
static void m_vuoto(const char *t, const char *c) { (void) t, (void) c; }
static void m_pieno(void) {}
static bool ora_c_e(const char *cartella, const char *nome) {
    char atteso[1024];
    snprintf(atteso, sizeof(atteso), "%s/image/%s/%s.png", tema_finto, cartella, nome);
    return strcmp(sfondo, atteso) == 0;
}
static void sfondo_di(const char *nome) { snprintf(sfondo_di_muos, sizeof(sfondo_di_muos), "%s/image/wall/%s.png", tema_finto, nome); }

static void prova_vuoti(void) {
    char comando[4096];
    if (!mkdtemp(tema_finto)) return esito(false, "cartella di prova");
    snprintf(comando, sizeof(comando), "mkdir -p %s/image/scorrimento/muxlaunch && touch %s/image/scorrimento/muxcollect.png "
             "%s/image/scorrimento/muxlaunch.png", tema_finto, tema_finto, tema_finto);
    if (system(comando)) return esito(false, "cartella di prova");
    falso_t schermo_a = {0}, schermo_b = {0}, parete = {0};
    elemento_t *schermo_ora = (elemento_t *) &schermo_a, *parete_ora = (elemento_t *) &parete;
    mu.metti_figura = m_sfondo, mu.carica_sfondo = m_carica, mu.mostra_vuoto = m_vuoto, mu.togli_vuoto = m_pieno;
    mu.ui_screen = &schermo_ora, mu.ui_img_wall = &parete_ora, mu.current_wall = sfondo_di_muos, mu.pronto = true;

    sfondo_di("muxcollect");
    load_wallpaper(schermo_ora, NULL, parete_ora, 0);
    esito(ora_c_e("wall", "muxcollect"), "elenco pieno: lo sfondo di muOS");
    empty_state_show("Nothing", NULL);
    esito(ora_c_e("scorrimento", "muxcollect"), "vuoto, messaggio dopo lo sfondo: riquadro largo");
    load_wallpaper(schermo_ora, NULL, parete_ora, 0);
    esito(ora_c_e("scorrimento", "muxcollect"), "vuoto, messaggio prima dello sfondo: riquadro largo");
    empty_state_hide();
    esito(ora_c_e("wall", "muxcollect"), "arriva la prima voce: torna lo sfondo di muOS");
    empty_state_show("Nothing", NULL);
    schermo_tolto(&(segnale_t) {.elemento = schermo_ora});
    load_wallpaper(schermo_ora, NULL, parete_ora, 0);
    esito(ora_c_e("wall", "muxcollect"), "schermata nuova allo stesso indirizzo di una vuota: sfondo di muOS");
    empty_state_show("Nothing", NULL);
    schermo_ora = (elemento_t *) &schermo_b;
    load_wallpaper(schermo_ora, NULL, parete_ora, 0);
    esito(ora_c_e("wall", "muxcollect"), "un'altra schermata: sfondo di muOS");
    sfondo_di("muxshot");
    load_wallpaper(schermo_ora, NULL, parete_ora, 0);
    empty_state_show("Nothing", NULL);
    esito(ora_c_e("wall", "muxshot"), "tema senza lo sfondo per il vuoto: resta quello di muOS");
    sfondo_di("muxlaunch/explore");
    load_wallpaper(schermo_ora, NULL, parete_ora, 0);
    esito(ora_c_e("wall", "muxlaunch/explore"), "sfondo di una voce del menu: non si tocca");
    vuoto = NULL;
    snprintf(comando, sizeof(comando), "rm -r %s", tema_finto);
    if (system(comando)) esito(false, "pulizia");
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
    prova_misure();
    printf(falliti ? "%d prove fallite\n" : "tutte bene\n", falliti);
    return falliti != 0;
}
