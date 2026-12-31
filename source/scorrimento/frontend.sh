#!/bin/sh
# Selettore scorrevole nelle liste. Sta in /opt/muos/script/device/rg34xx-sp/frontend.sh: muOS lo legge da solo
# (DEVICE_SCRIPT in script/mux/frontend.sh) e usa il DEVICE_FRONTEND_EXEC di qui per avviare il menu.
# Carica /opt/scorrimento/scorrimento.so nel solo muxfrontend, e solo se i file del menu sono quelli per cui è fatta.
#   spegnere:    touch /opt/scorrimento/spento      (vale dal prossimo avvio del menu)
#   guasto:      lo scrive questo script se il menu esce male con la libreria; finché c'è si parte senza
SCORRE=/opt/scorrimento
SCORRE_RAPIDE=0

SCORRE_SI_PUO() {
	[ "$SCORRE_RAPIDE" -lt 3 ] && [ -f "$SCORRE/scorrimento.so" ] && [ ! -e "$SCORRE/spento" ] &&
		[ ! -e "$SCORRE/guasto" ] || return 1

	# Le impronte costano un secondo: si rifanno solo se i file sono cambiati
	SCORRE_FIRMA=$(awk '{ print $2 }' "$SCORRE/impronte.sha256" | xargs stat -c '%n %s %Y') || return 1
	[ "$SCORRE_FIRMA" = "$(cat "$SCORRE/firma" 2>/dev/null)" ] && return 0
	if sha256sum -c "$SCORRE/impronte.sha256" >/dev/null 2>&1; then
		printf '%s\n' "$SCORRE_FIRMA" >"$SCORRE/firma"
		return 0
	fi
	LOG_WARN "$0" 0 "FRONTEND" "scorrimento: il menu di muOS è cambiato, si parte senza"
	return 1
}

DEVICE_FRONTEND_EXEC() {
	if ! SCORRE_SI_PUO; then
		EXEC_MUX "$@"
		return
	fi

	read -r SCORRE_INIZIO _ </proc/uptime
	export LD_PRELOAD="$SCORRE/scorrimento.so"
	EXEC_MUX "$@"
	unset LD_PRELOAD
	read -r SCORRE_FINE _ </proc/uptime

	case "$MODULE_RC" in
		0) ;;
		129 | 130 | 137 | 143) return "$MODULE_RC" ;; # chiuso da fuori
		*)
			printf 'uscita %s dopo %s-%s secondi\n' "$MODULE_RC" "$SCORRE_INIZIO" "$SCORRE_FINE" >"$SCORRE/guasto"
			LOG_ERROR "$0" 0 "FRONTEND" "scorrimento: menu uscito con $MODULE_RC, dal prossimo avvio si parte senza"
			return "$MODULE_RC"
			;;
	esac

	# Uscite regolari ma immediate, una dietro l'altra, senza un gioco da avviare: per questa accensione si smette
	if [ ! -s "$ROM_GO" ] && [ $((${SCORRE_FINE%.*} - ${SCORRE_INIZIO%.*})) -lt 5 ]; then
		SCORRE_RAPIDE=$((SCORRE_RAPIDE + 1))
	else
		SCORRE_RAPIDE=0
	fi
}
