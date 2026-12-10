#!/usr/bin/env python3
"""Gera de onde vêm os itens do Caeldun que não têm receita: pesca, bichos, grama, folhas...

Saída: pack/overrides/kubejs/data/ (o KubeJS carrega essa pasta como datapack).
Não vai para pack/datapack porque o gen_worldgen.py apaga aquela pasta inteira.

Cada fonte é um "global loot modifier" do NeoForge (neoforge:add_table): quando o jogo sorteia a
tabela de loot vanilla, sorteia também a nossa e junta os itens. Nada do vanilla sai.

Uso: python3 tools/gen_loot.py
"""
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "pack" / "overrides" / "kubejs" / "data"
NS = "caeldun"


def item(i, peso=1, n=None, cond=None):
    e = {"type": "minecraft:item", "name": i, "weight": peso}
    if n:
        e["functions"] = [{"function": "minecraft:set_count",
                           "count": {"type": "minecraft:uniform", "min": n[0], "max": n[1]}}]
    if cond:
        e["conditions"] = cond
    return e


def tabela(tipo, entradas, saque=False):
    pool = {"rolls": 1, "entries": entradas}
    if saque:  # pilhagem (looting) aumenta a quantidade
        pool["functions"] = [{"function": "minecraft:enchanted_count_increase",
                              "enchantment": "minecraft:looting",
                              "count": {"type": "minecraft:uniform", "min": 0, "max": 1}}]
    return {"type": f"minecraft:{tipo}", "pools": [pool]}


def bioma(tag):
    return {"condition": "minecraft:location_check", "predicate": {"biomes": tag}}


def chance(p):
    return {"condition": "minecraft:random_chance", "chance": p}


def de(*tabelas):
    c = [{"condition": "neoforge:loot_table_id", "loot_table_id": t} for t in tabelas]
    return c[0] if len(c) == 1 else {"condition": "minecraft:any_of", "terms": c}


def nao(c):
    return {"condition": "minecraft:inverted", "term": c}


SEDA = {"condition": "minecraft:match_tool", "predicate": {"predicates": {"minecraft:enchantments": [
    {"enchantments": "minecraft:silk_touch", "levels": {"min": 1}}]}}}
MAR = {"condition": "minecraft:any_of", "terms": [bioma("#minecraft:is_ocean"), bioma("#minecraft:is_beach")]}
FLORESTA = bioma("#minecraft:is_forest")
C = lambda n: f"{NS}:{n}"

TABELAS = {
    # pesca: peixe de mar no oceano e na praia, de água doce no resto
    "pesca/mar": tabela("fishing", [item(C("raw_mackerel"), 30), item(C("raw_wrasse"), 20),
                                    item(C("raw_gurnard"), 20), item(C("raw_dogfish"), 10)]),
    "pesca/doce": tabela("fishing", [item(C("raw_trout"), 30), item(C("raw_perch"), 30),
                                     item(C("raw_pike"), 15)]),
    # bichos
    "bichos/cavalo": tabela("entity", [item(C("raw_horse_meat"), n=(1, 3))], saque=True),
    "bichos/lula": tabela("entity", [item(C("raw_squid_meat"), n=(1, 2))], saque=True),
    "bichos/sapo": tabela("entity", [item(C("raw_bullfrog_meat"))], saque=True),
    "bichos/golfinho": tabela("entity", [item(C("blubber"), n=(1, 2))], saque=True),
    # quebrar grama: forrageio
    "grama": tabela("block", [
        item(C("mugwort"), 20), item(C("marrow_chunk"), 15), item(C("braeleaf"), 12),
        item(C("raw_snail_meat"), 10), item(C("lesser_celandine"), 10), item(C("thrift"), 6),
        item(C("foxglove"), 10, cond=[FLORESTA]), item(C("wood_anemone"), 10, cond=[FLORESTA]),
        item(C("bluebell"), 10, cond=[FLORESTA]),
    ]),
    # folhas (inclusive as que caem sozinhas)
    "folhas/aveleira": tabela("block", [item(C("hazel"))]),
    "folhas/salgueiro": tabela("block", [item(C("red_willow_cutting"))]),
    # trepadeira: uvas
    "trepadeira": tabela("block", [item(C("grapes"), 40), item(C("red_grapes"), 25),
                                   item(C("white_grapes"), 25), item(C("grapevine_cutting"), 10)]),
    "ametista": tabela("block", [item(C("crystalline_tear"))]),
    "diamante": tabela("block", [item(C("diamondium_ingot"))]),
}

# nome: (condições, tabela)
MODIFICADORES = {
    "pesca_mar": ([de("minecraft:gameplay/fishing"), MAR, chance(0.5)], "pesca/mar"),
    "pesca_doce": ([de("minecraft:gameplay/fishing"), nao(MAR), chance(0.5)], "pesca/doce"),
    "cavalo": ([de("minecraft:entities/horse", "minecraft:entities/donkey", "minecraft:entities/mule")],
               "bichos/cavalo"),
    "lula": ([de("minecraft:entities/squid", "minecraft:entities/glow_squid")], "bichos/lula"),
    "sapo": ([de("minecraft:entities/frog")], "bichos/sapo"),
    "golfinho": ([de("minecraft:entities/dolphin")], "bichos/golfinho"),
    "grama": ([de("minecraft:blocks/short_grass", "minecraft:blocks/tall_grass",
                  "minecraft:blocks/fern", "minecraft:blocks/large_fern"), chance(0.08)], "grama"),
    "aveleira": ([de("minecraft:blocks/oak_leaves", "minecraft:blocks/birch_leaves",
                     "minecraft:blocks/dark_oak_leaves"), chance(0.03)], "folhas/aveleira"),
    "salgueiro": ([de("minecraft:blocks/mangrove_leaves", "minecraft:blocks/oak_leaves"),
                   bioma("#c:is_swamp"), chance(0.04)], "folhas/salgueiro"),
    "trepadeira": ([de("minecraft:blocks/vine"), chance(0.15)], "trepadeira"),
    "ametista": ([de("minecraft:blocks/amethyst_cluster"), chance(0.15)], "ametista"),
    # diamante só existe nas Outer Isles: o diamondium vira mercadoria de lá
    "diamante": ([de("minecraft:blocks/diamond_ore", "minecraft:blocks/deepslate_diamond_ore"),
                  nao(SEDA)], "diamante"),
}


def escreve(rel, obj):
    p = OUT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n")


def main():
    for d in (OUT / NS / "loot_table" / "extra", OUT / NS / "loot_modifiers", OUT / "neoforge"):
        shutil.rmtree(d, ignore_errors=True)
    for nome, t in TABELAS.items():
        escreve(f"{NS}/loot_table/extra/{nome}.json", t)
    for nome, (cond, t) in MODIFICADORES.items():
        assert t in TABELAS, t
        escreve(f"{NS}/loot_modifiers/{nome}.json",
                {"type": "neoforge:add_table", "conditions": cond, "table": f"{NS}:extra/{t}"})
    escreve("neoforge/loot_modifiers/global_loot_modifiers.json",
            {"replace": False, "entries": [f"{NS}:{n}" for n in MODIFICADORES]})
    print(f"ok: {len(TABELAS)} tabelas, {len(MODIFICADORES)} modificadores em {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
