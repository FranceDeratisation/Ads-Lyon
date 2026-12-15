#!/usr/bin/env bash
# Installe les dépendances et les graisses Montserrat utilisées par le moteur.
set -e
cd "$(dirname "$0")"
pip install -q --break-system-packages cairocffi fonttools numpy 2>/dev/null || pip install -q cairocffi fonttools numpy
mkdir -p ~/.fonts
python3 - <<'P'
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
src = "../fonts/Montserrat[wght].ttf"
for w, name in [(900, "MontBlack"), (800, "MontXBold"), (600, "MontSemi")]:
    f = instantiateVariableFont(TTFont(src), {"wght": w})
    for r in f["name"].names:
        if r.nameID in (1, 16, 4, 6): r.string = name
        if r.nameID in (2, 17): r.string = "Regular"
    f["OS/2"].usWeightClass = 400
    f.save(f"{__import__('os').path.expanduser('~')}/.fonts/{name}.ttf")
P
fc-cache -f >/dev/null
fc-list | grep -c "Mont" >/dev/null && echo "Polices OK"
