#!/usr/bin/env python3
"""Regras do Caeldun no datapack (roda depois de gen_worldgen.py).

Uso: python3 tools/gen_rules.py <jar do Create>
  - Mending e Looting fora da mesa de encantamento, dos aldeões e do loot
  - End bloqueado: olho do ender sem receita
  - Create: sem bônus de esmagar minério e de lavar cascalho/minério triturado
    (a bateia, do mod gold-panning, continua sendo a fonte de pepitas e sílex)
"""
import json
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "pack" / "datapack" / "caeldun" / "data"
# com a condição falsa o NeoForge descarta a receita antes de ler o resto
DISABLED = {"neoforge:conditions": [{"type": "neoforge:false"}]}


def write(rel, obj):
    p = DATA / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n")


def enchantments():
    # NeoForge aceita "remove" em tags: tira só esses e mantém o que outros mods somarem
    for tag in ["non_treasure", "treasure", "tradeable", "on_random_loot", "on_traded_equipment",
                "on_mob_spawn_equipment", "in_enchanting_table"]:
        write(f"minecraft/tags/enchantment/{tag}.json",
              {"replace": False, "values": [], "remove": [
                  "minecraft:mending", "minecraft:looting",
                  # Lightman's Currency: conserta o item gastando moedas = mending disfarçado
                  {"id": "lightmanscurrency:money_mending", "required": False}]})


def end():
    write("minecraft/recipe/ender_eye.json", DISABLED)


def create_nerfs(jar):
    n = 0
    with zipfile.ZipFile(jar) as z:
        for name in z.namelist():
            if not name.startswith("data/create/recipe/") or not name.endswith(".json"):
                continue
            rel = name[len("data/"):]
            r = json.loads(z.read(name))
            kind = r.get("type")
            res = r.get("results", [])
            if kind == "create:crushing" and name.split("/")[-1].endswith("_ore.json"):
                main = res[0]["id"]
                new = [x for x in res if not (x.get("chance") is not None and x["id"] == main)]
            elif kind == "create:splashing" and "crushed_raw_" in name:
                new = [x for x in res if x.get("chance") is None]
            elif kind == "create:splashing" and name.split("/")[-1] in ("gravel.json", "red_sand.json", "sand.json", "soul_sand.json"):
                write(rel, DISABLED)
                n += 1
                continue
            else:
                continue
            if new != res:
                r["results"] = new
                write(rel, r)
                n += 1
    return n


def main():
    if len(sys.argv) < 2:
        sys.exit("passe o caminho do jar do Create")
    enchantments()
    end()
    n = create_nerfs(sys.argv[1])
    print(f"ok: regras de encantamento, End e {n} receitas do Create ajustadas")


if __name__ == "__main__":
    main()
