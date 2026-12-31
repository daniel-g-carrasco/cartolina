#!/bin/bash
# Compila scorrimento.so per la console (aarch64) in un contenitore: niente da installare sul portatile.
#   compila.sh [traccia]     il risultato va in uscita/; con «traccia» la libreria scrive /tmp/scorrimento.traccia
#   compila.sh impronte      scrive solo uscita/impronte.h, che serve anche a prova_figura.sh
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"
mkdir -p uscita
{
  echo '/* Scritto da compila.sh a partire da impronte.tsv. */'
  echo 'static const struct { const char *nome, *build_id; } impronte[] = {'
  awk -F'\t' '/\.so\t/ { n = split($1, p, "/"); printf "    {\"%s\", \"%s\"},\n", p[n], $3 }' impronte.tsv
  echo '};'
} >uscita/impronte.h
[ "${1:-}" != impronte ] || exit 0
immagine=localhost/scorrimento-aarch64
podman image exists $immagine || podman build --platform linux/amd64 -q -t $immagine - <<'C'
FROM docker.io/library/debian:trixie-slim
RUN apt-get update && apt-get install -y --no-install-recommends gcc-aarch64-linux-gnu libc6-dev-arm64-cross && rm -rf /var/lib/apt/lists/*
C
nome=scorrimento.so opzioni=()
[ "${1:-}" = traccia ] && nome=scorrimento-traccia.so opzioni=(-DTRACCIA)
podman run --rm --platform linux/amd64 --network none --security-opt label=disable -v "$PWD:/lavoro" -w /lavoro $immagine \
  aarch64-linux-gnu-gcc -std=gnu17 -O2 -Wall -Wextra -Werror -fPIC -shared -fvisibility=hidden -mcpu=cortex-a53 \
  -Wl,-z,now -Wl,--no-undefined -s "${opzioni[@]}" -Iuscita -o "uscita/$nome" scorrimento.c
sha256sum "uscita/$nome"
