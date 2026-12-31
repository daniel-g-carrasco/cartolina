#!/bin/sh
# HELP: The selection glides through menus and lists instead of jumping. Open once to turn it on, again to turn it off. Made for muOS 2612 Supernova.
# ICON: glide
# GRID: Glide

QUI=$(dirname "$(readlink -f "$0")")

# muxmessage disegna ed esce: la scritta resta fino al prossimo disegno
DICI() {
	/opt/muos/frontend/module/muxmessage "$1" "$2"
	sleep "$3"
}

if sh "$QUI/interruttore.sh" c_e; then
	sh "$QUI/interruttore.sh" togli
	ESITO=$? FATTO="Smooth Selection is off\n\nThe menu restarts in a moment"
else
	sh "$QUI/interruttore.sh" metti
	ESITO=$? FATTO="Smooth Selection is on\n\nThe menu restarts in a moment\n\nOpen it again to turn it off"
fi

case "$ESITO" in
	0) DICI 100 "$FATTO" 3; sh "$QUI/interruttore.sh" riavvia ;;
	2) DICI 0 "Nothing changed\n\nSmooth Selection is made for the menu of muOS 2612 Supernova, and this one is different" 7 ;;
	3) DICI 0 "Nothing changed\n\nThis console already has a menu script of its own, and Smooth Selection will not touch it" 7 ;;
	*) DICI 0 "Smooth Selection could not write its files\n\nThe menu stays as it was" 7 ;;
esac
