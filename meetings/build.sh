#!/bin/sh
# Render one deck and copy the result into docs/, where the site publishes it.
#   ./build.sh meeting-2026-10-01-project-a
# Only decks whose .qmd source is in this directory can be built.
set -e
cd "$(dirname "$0")"
deck="${1:?usage: ./build.sh <deck name, without .qmd>}"
[ -f "$deck.qmd" ] || { echo "no source file $deck.qmd in meetings/" >&2; exit 1; }
quarto render "$deck.qmd"
cp "_output/$deck.html" "../docs/$deck.html"
echo "wrote docs/$deck.html"
