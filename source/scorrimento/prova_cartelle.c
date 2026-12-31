/* Il riconoscimento dei nomi delle cartelle di scorrimento.c, da solo: lo usa tests/test_cartelle.py.
 *   prova_cartelle TEMA <nomi >schede     un nome per riga; in uscita la scheda, «-» se è un'altra cosa, vuoto se non si riconosce */
#include "scorrimento.c"

int main(const int quanti, char **argomenti) {
    const char *tema = quanti > 1 ? argomenti[1] : "";
    char nome[1024];
    mu.theme_base = &tema;
    leggi_tabella();
    if (!cartelle.quante) return 1;
    while (fgets(nome, sizeof(nome), stdin)) {
        nome[strcspn(nome, "\n")] = 0;
        const char *scheda = scheda_della_cartella(nome);
        puts(scheda ? scheda : "");
    }
    return 0;
}
