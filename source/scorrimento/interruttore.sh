#!/bin/sh
# Mette e toglie il selettore scorrevole, sulla console. Lo usano l'applicazione da scaricare (app/) e installa.sh.
#   interruttore.sh metti     dai file accanto a questo script: scorrimento.so, frontend.sh, impronte.sha256
#                             esce con 2 se il menu non è quello giusto, con 3 se il gancio è di altri, con 4 se la copia non riesce
#   interruttore.sh togli
#   interruttore.sh c_e       esce con 0 se è installato
#   interruttore.sh riavvia   riavvia il menu, da un processo a parte
# Non cambia nessun file di muOS: aggiunge /opt/scorrimento e il gancio, che di serie quasi nessuna console ha. Cambia due impostazioni che
# coprirebbero il movimento e, quando si toglie, rimette quelle di prima.
RADICE=${SCORRE_RADICE:-}                 # solo per le prove
. "$RADICE/opt/muos/script/var/service.sh"
QUI=$(dirname "$(readlink -f "$0")")
CASA=$RADICE/opt/scorrimento
GANCI=$RADICE/opt/muos/script/device
GANCIO=$GANCI/$(GET_VAR device board/name)/frontend.sh

# Chiave, valore che serve, valore di serie: la scossa della riga scelta (0 = Disabled) e la dissolvenza delle copertine (13 = Disabled),
# che con un valore diverso muOS disegna da sé. Le stesse di catalogo.py
IMPOSTAZIONI="visual/selectionanimation 0 2
visual/boxarttransition 13 0"

IMPOSTA() {
	[ -e "$CASA/prima" ] || echo "$IMPOSTAZIONI" | while read -r CHIAVE SERVE SERIE; do
		PRIMA=$(GET_VAR config "$CHIAVE")
		echo "$CHIAVE $SERVE ${PRIMA:-$SERIE}"
	done >"$CASA/prima"
	while read -r CHIAVE SERVE PRIMA; do SET_VAR config "$CHIAVE" "$SERVE" || return 1; done <"$CASA/prima"
}

RIMETTI() {
	[ -e "$CASA/prima" ] || return 0
	# Un valore cambiato nel frattempo da chi usa la console resta il suo
	while read -r CHIAVE SERVE PRIMA; do
		if [ "$(GET_VAR config "$CHIAVE")" = "$SERVE" ]; then SET_VAR config "$CHIAVE" "$PRIMA"; fi
	done <"$CASA/prima"
}

NOSTRO() { grep -qs /opt/scorrimento "$1"; }

TOGLI() {
	RIMETTI
	if NOSTRO "$GANCIO"; then rm -f "$GANCIO"; fi
	rmdir "$(dirname "$GANCIO")" 2>/dev/null        # solo se l'abbiamo fatta noi: le altre non sono vuote
	(cd "$CASA" 2>/dev/null && rm -f scorrimento.so nuova.so impronte.sha256 prima firma spento guasto)
	rmdir "$CASA" 2>/dev/null
	sync
	[ ! -e "$GANCIO" ] && [ ! -e "$CASA" ]
}

METTI() {
	(cd "$RADICE/" && sed "s# /# #" "$QUI/impronte.sha256" | sha256sum -c >/dev/null 2>&1) || return 2
	# Un gancio che non è il nostro non si tocca, nemmeno quello per tutte le console: il nostro lo coprirebbe
	for G in "$GANCIO" "$GANCI/frontend.sh"; do [ ! -e "$G" ] || NOSTRO "$G" || return 3; done
	# Spostamento atomico: il menu aperto tiene la copia vecchia. Il gancio per ultimo: finché manca, non cambia niente
	mkdir -p "$CASA" "$(dirname "$GANCIO")" && rm -f "$CASA/guasto" "$CASA/firma" "$CASA/spento" &&
		cp "$QUI/impronte.sha256" "$CASA/impronte.sha256" &&
		cp "$QUI/scorrimento.so" "$CASA/nuova.so" && chmod 755 "$CASA/nuova.so" && mv "$CASA/nuova.so" "$CASA/scorrimento.so" && IMPOSTA &&
		cp "$QUI/frontend.sh" "$GANCIO.nuovo" && chmod 755 "$GANCIO.nuovo" && mv "$GANCIO.nuovo" "$GANCIO" && sync &&
		cmp -s "$QUI/scorrimento.so" "$CASA/scorrimento.so" && cmp -s "$QUI/frontend.sh" "$GANCIO" && return
	rm -f "$GANCIO.nuovo"
	TOGLI
	return 4
}

RIAVVIA() {
	setsid sh -c '. "$1/opt/muos/script/var/service.sh"; sleep 1; FRONTEND stop; sleep 1; FRONTEND start' - "$RADICE" >/dev/null 2>&1 </dev/null &
}

case "${1:-}" in
	metti) METTI ;;
	togli) TOGLI ;;
	c_e) NOSTRO "$GANCIO" || exit 1 ;;
	riavvia) RIAVVIA ;;
	*) sed -n '2,9p' "$0"; exit 1 ;;
esac
