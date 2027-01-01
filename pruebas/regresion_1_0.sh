#!/bin/sh
# Las pruebas y las hojas de la 1.0, sin tocar, sobre el código actual. Demuestra que una marca con hojas 1.0 sigue funcionando. Necesita git y la rama version-1.0.
set -e
R=$(cd "$(dirname "$0")/.." && pwd); T=$(mktemp -d); B=$(git -C "$R" rev-parse -q --verify version-1.0 || git -C "$R" rev-parse origin/version-1.0)
cp -r "$R/." "$T"; rm -rf "$T/.git" "$T/pruebas" "$T/plantillas"; git -C "$R" archive "$B" pruebas plantillas | tar x -C "$T"
python3 "$T/pruebas/correr.py"; rm -rf "$T"
