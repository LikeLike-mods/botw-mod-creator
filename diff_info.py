import sys

import oead

from botwlibs.paths import find_file
from botwlibs.data.game_paths import OUTPUT


def load(path):
    return oead.byml.from_binary(oead.yaz0.decompress(path.read_bytes()))


def entry(info, name):
    for e in info["Actors"]:
        if e["name"] == name:
            return e
    return None

def show(value):
    try:
        return oead.byml.to_text(value).strip()
    except Exception:
        return str(value)


if len(sys.argv) != 3:
    print("Usage : py diff_info.py NomDuMod NomActeur")
    sys.exit()

mod_name, actor = sys.argv[1], sys.argv[2]

game = entry(load(find_file("Actor/ActorInfo.product.sbyml")), actor)
mod_file = OUTPUT / "TestWeaponAndShirt" / "content" / "Actor" / "ActorInfo.product.sbyml"

if not mod_file.exists():
    print("Pas d'ActorInfo dans ce mod :", mod_file)
    sys.exit()

mod = entry(load(mod_file), actor)
if game is None or mod is None:
    print("Acteur introuvable dans l'un des deux ActorInfo")
    sys.exit()

diffs = 0
for key, old in game.items():
    new = mod[key] if key in mod else None
    if show(old) != show(new):
        print(f"{key} : {show(old)}  ->  {show(new)}")
        diffs += 1

print(f"\n{diffs} différence(s) entre le jeu et le mod pour {actor}")