#!/bin/bash
# Compila ed esegue prova_figura.c sul portatile.
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"
./compila.sh impronte
gcc -std=gnu17 -g -O1 -Wall -Wextra -Wno-missing-field-initializers -fsanitize=undefined -fsanitize-trap=all -Iuscita -o uscita/prova_figura prova_figura.c -lm
exec uscita/prova_figura
