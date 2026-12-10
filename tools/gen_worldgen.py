#!/usr/bin/env python3
"""Gera o datapack de worldgen do Caeldun (biomas, minérios por terra, tags).

Uso: python3 tools/gen_worldgen.py <pasta data/ do jar vanilla 1.21.1>
Saída: pack/datapack/caeldun/  (pack.mcmeta + data/)

Os biomas partem de um bioma vanilla de modelo, com:
  - todos os minérios vanilla e as árvores removidos (as árvores vêm do WorldPainter);
  - os minérios da terra (tabela em docs/minerios.md) no passo underground_ores;
  - clima, cores e mobs próprios.
"""
import copy
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "pack" / "datapack" / "caeldun"
NS = "caeldun"

# ---------------------------------------------------------------- minérios

def trap(lo, hi):
    return {"type": "minecraft:trapezoid", "min_inclusive": {"absolute": lo}, "max_inclusive": {"absolute": hi}}

def unif(lo, hi):
    return {"type": "minecraft:uniform", "min_inclusive": {"absolute": lo}, "max_inclusive": {"absolute": hi}}

def placed(feature, height, count=None, rarity=None):
    p = []
    if count is not None:
        p.append({"type": "minecraft:count", "count": count})
    if rarity is not None:
        p.append({"type": "minecraft:rarity_filter", "chance": rarity})
    p += [{"type": "minecraft:in_square"}, {"type": "minecraft:height_range", "height": height}, {"type": "minecraft:biome"}]
    return {"feature": feature, "placement": p}

STONE = {"predicate_type": "minecraft:tag_match", "tag": "minecraft:stone_ore_replaceables"}
DEEP = {"predicate_type": "minecraft:tag_match", "tag": "minecraft:deepslate_ore_replaceables"}

CONFIGURED = {
    # quartzo em pedra (Northlands); vanilla só tem em netherrack
    "ore_quartz_stone": {"type": "minecraft:ore", "config": {"size": 10, "discard_chance_on_air_exposure": 0.0, "targets": [
        {"target": STONE, "state": {"Name": "minecraft:nether_quartz_ore"}},
        {"target": DEEP, "state": {"Name": "minecraft:nether_quartz_ore"}}]}},
    # pedregulhos de cobre na superfície do Breadbasket
    "copper_boulder": {"type": "minecraft:forest_rock", "config": {"state": {"Name": "minecraft:copper_ore"}}},
    # cinzas/magma da Burning Isle
    "ore_magma_stone": {"type": "minecraft:ore", "config": {"size": 24, "discard_chance_on_air_exposure": 0.0, "targets": [
        {"target": STONE, "state": {"Name": "minecraft:magma_block"}}]}},
    "ore_blackstone_stone": {"type": "minecraft:ore", "config": {"size": 48, "discard_chance_on_air_exposure": 0.0, "targets": [
        {"target": STONE, "state": {"Name": "minecraft:blackstone"}}]}},
}

PLACED = {
    # traço global: veios esparsos de carvão, cobre e ferro (Y −60..300) em toda terra
    "trace_coal":   placed("minecraft:ore_coal",        unif(-60, 300), count=4),
    "trace_copper": placed("minecraft:ore_copper_small", unif(-60, 300), count=3),
    "trace_iron":   placed("minecraft:ore_iron_small",  unif(-60, 300), count=3),
    # Rainlands: ferro (rico)
    "rain_iron_main":  placed("minecraft:ore_iron", trap(-24, 200), count=24),   # centro Y 88
    "rain_iron_upper": placed("minecraft:ore_iron", trap(80, 384), count=90),    # pico Y 232, só onde tem montanha
    "rain_iron_lower": placed("minecraft:ore_iron", trap(-64, 96), count=10),    # pico Y 16
    "rain_iron_small": placed("minecraft:ore_iron_small", unif(-64, 72), count=10),
    # Northlands: carvão, ferro médio, quartzo
    "north_coal_lower": placed("minecraft:ore_coal", trap(0, 192), count=20),    # centro Y 96
    "north_coal_upper": placed("minecraft:ore_coal", unif(136, 319), count=30),
    "north_iron":       placed("minecraft:ore_iron", trap(-24, 112), count=8),   # centro Y 44
    "north_quartz":     placed(f"{NS}:ore_quartz_stone", trap(-48, 128), count=12),  # pico Y 40
    # Breadbasket: cobre (bolsões + pedregulhos), esmeralda regional
    "bread_copper":       placed("minecraft:ore_copper_large", trap(-16, 112), count=16),  # pico Y 48
    "bread_copper_small": placed("minecraft:ore_copper_small", trap(-16, 112), count=10),
    "emerald_regional":   placed("minecraft:ore_emerald", trap(-16, 200), count=30),       # centro Y 92
    # Outer Isles: ouro, diamante, redstone
    "outer_gold":           placed("minecraft:ore_gold", trap(-64, 32), count=8),           # centro −16
    "outer_gold_lower":     placed("minecraft:ore_gold_buried", unif(-64, -48), count=3),
    "outer_diamond":        placed("minecraft:ore_diamond_small", trap(-64, 16), count=9),  # centro −24
    "outer_diamond_large":  placed("minecraft:ore_diamond_large", trap(-64, 16), rarity=6),
    "outer_diamond_buried": placed("minecraft:ore_diamond_buried", trap(-64, 16), count=4),
    "outer_redstone":       placed("minecraft:ore_redstone", unif(-64, 15), count=6),
    "outer_redstone_lower": placed("minecraft:ore_redstone", trap(-96, -32), count=10),
    # Spiderholme: lápis rico e zinco (Create)
    "spider_lapis":        placed("minecraft:ore_lapis", trap(-32, 32), count=6),           # centro Y 0
    "spider_lapis_buried": placed("minecraft:ore_lapis_buried", trap(-32, 32), count=6),
    "spider_zinc":         placed("create:zinc_ore", trap(-63, 70), count=10),
    # Ardcarran: lápis −64..64
    "ardcarran_lapis":     placed("minecraft:ore_lapis_buried", unif(-64, 64), count=8),
    # Burning Isle: pedra queimada
    "burning_magma":      placed(f"{NS}:ore_magma_stone", unif(-64, 120), count=6),
    "burning_blackstone": placed(f"{NS}:ore_blackstone_stone", unif(-64, 160), count=10),
}
PLACED["copper_boulder"] = {"feature": f"{NS}:copper_boulder", "placement": [
    {"type": "minecraft:rarity_filter", "chance": 12}, {"type": "minecraft:in_square"},
    {"type": "minecraft:heightmap", "heightmap": "MOTION_BLOCKING"}, {"type": "minecraft:biome"}]}

TRACE = ["trace_coal", "trace_copper", "trace_iron"]
LAND_ORES = {
    "outer":       TRACE + ["outer_gold", "outer_gold_lower", "outer_diamond", "outer_diamond_large",
                            "outer_diamond_buried", "outer_redstone", "outer_redstone_lower"],
    "north":       TRACE + ["north_coal_lower", "north_coal_upper", "north_iron", "north_quartz"],
    "spider":      TRACE + ["spider_lapis", "spider_lapis_buried", "spider_zinc"],
    "bread":       TRACE + ["bread_copper", "bread_copper_small", "emerald_regional"],
    "rain":        TRACE + ["rain_iron_main", "rain_iron_upper", "rain_iron_lower", "rain_iron_small"],
    "water":       TRACE,
}

# ---------------------------------------------------------------- biomas

def sp(t, w, lo, hi):
    return {"type": t, "weight": w, "minCount": lo, "maxCount": hi}

FARM = [sp("minecraft:pig", 10, 2, 4), sp("minecraft:chicken", 10, 2, 4), sp("minecraft:cow", 8, 2, 4)]
SHEEP = [sp("minecraft:sheep", 12, 2, 4)]

def rgb(r, g, b):
    return (r << 16) | (g << 8) | b

# id: (terra, modelo vanilla, temperatura, umidade, extras)
REGIONS = {
    "fearnmuir":    ("outer",  "windswept_hills",          0.20, 0.6, {"sheep": True, "grass": rgb(138, 155, 104)}),
    "dunbarra":     ("outer",  "windswept_gravelly_hills", 0.20, 0.6, {"sheep": True, "grass": rgb(130, 146, 100)}),
    "burning_isle": ("outer",  "badlands",                 2.00, 0.0, {"burning": True}),
    "ardveil":      ("north",  "old_growth_spruce_taiga",  0.25, 0.8, {"geode": True}),
    "dunross":      ("north",  "old_growth_pine_taiga",    0.25, 0.8, {"geode": True}),
    "sgorrachan":   ("north",  "windswept_hills",          0.15, 0.5, {"geode": True, "sheep": True}),
    "ardcarran":    ("north",  "taiga",                    0.25, 0.8, {"geode": True, "extra": ["ardcarran_lapis", "emerald_regional"]}),
    "ruannis":      ("spider", "dark_forest",              0.40, 0.8, {}),
    "maigor":       ("spider", "dark_forest",              0.40, 0.8, {}),
    "cannoch":      ("spider", "forest",                   0.40, 0.8, {}),
    "colvane":      ("bread",  "plains",                   0.90, 0.5, {"boulders": True}),
    "tirwenn":      ("bread",  "plains",                   0.90, 0.5, {"boulders": True}),
    "morvethan":    ("rain",   "forest",                   0.70, 0.9, {}),
    "ionfarr":      ("rain",   "windswept_forest",         0.60, 0.9, {"sheep": True}),
    "ardnamor":     ("rain",   "birch_forest",             0.70, 0.9, {}),
    "mar_raso":     ("water",  "lukewarm_ocean",           0.50, 0.5, {}),
    "abismo":       ("water",  "deep_cold_ocean",          0.50, 0.5, {}),
    "rio":          ("water",  "river",                    0.50, 0.5, {}),
}

DROP_PREFIX = ("minecraft:ore_", "minecraft:trees_", "minecraft:monster_room", "minecraft:amethyst_geode",
               "minecraft:lake_lava_surface", "minecraft:spring_lava")
KEEP_ORE = {"minecraft:ore_dirt", "minecraft:ore_gravel", "minecraft:ore_granite_upper", "minecraft:ore_granite_lower",
            "minecraft:ore_diorite_upper", "minecraft:ore_diorite_lower", "minecraft:ore_andesite_upper",
            "minecraft:ore_andesite_lower", "minecraft:ore_tuff", "minecraft:ore_clay"}
UNDERGROUND_ORES = 6
LOCAL_MODIFICATIONS = 2
VEGETAL = 9


def build_biome(vanilla, rid, land, template, temp, down, extra):
    b = copy.deepcopy(json.loads((vanilla / "worldgen/biome" / f"{template}.json").read_text()))
    b["temperature"] = temp
    b["downfall"] = down
    b["has_precipitation"] = not extra.get("burning")
    b.pop("temperature_modifier", None)
    feats = [[f for f in step if f in KEEP_ORE or not f.startswith(DROP_PREFIX)] for step in b["features"]]
    while len(feats) < 11:
        feats.append([])
    feats[UNDERGROUND_ORES] += [f"{NS}:{o}" for o in LAND_ORES[land] + extra.get("extra", [])]
    if extra.get("geode"):
        feats[LOCAL_MODIFICATIONS].insert(0, "minecraft:amethyst_geode")  # mesma ordem do vanilla
    if extra.get("boulders"):
        feats[LOCAL_MODIFICATIONS].append(f"{NS}:copper_boulder")
    if extra.get("burning"):
        feats[UNDERGROUND_ORES] += [f"{NS}:burning_magma", f"{NS}:burning_blackstone"]
        feats[1] = ["minecraft:lake_lava_underground", "minecraft:lake_lava_surface"]
        feats[VEGETAL] = []
    b["features"] = feats

    s = b["spawners"]
    creature = [c for c in s.get("creature", []) if c["type"] != "minecraft:sheep"]
    if land == "water":
        pass
    elif extra.get("burning"):
        creature = []
        s["monster"] = [sp("minecraft:blaze", 40, 1, 3), sp("minecraft:magma_cube", 30, 1, 2),
                        sp("minecraft:skeleton", 20, 1, 2), sp("minecraft:zombie", 10, 1, 2)]
    else:
        if not creature:
            creature = copy.deepcopy(FARM)
        if extra.get("sheep"):
            creature += SHEEP
    s["creature"] = creature
    b["spawners"] = s

    eff = b["effects"]
    if "grass" in extra:
        eff["grass_color"] = extra["grass"]
        eff["foliage_color"] = extra["grass"]
    if extra.get("burning"):
        eff.update({"sky_color": rgb(120, 110, 105), "fog_color": rgb(110, 90, 80),
                    "grass_color": rgb(110, 95, 70), "foliage_color": rgb(110, 95, 70)})
        eff["particle"] = {"options": {"type": "minecraft:white_ash"}, "probability": 0.02}
    return b

# ---------------------------------------------------------------- tags

TAGS = {
    "minecraft:is_overworld": list(REGIONS),
    "minecraft:is_ocean": ["mar_raso", "abismo"],
    "minecraft:is_deep_ocean": ["abismo"],
    "minecraft:is_river": ["rio"],
    "minecraft:is_forest": ["ardveil", "dunross", "ardcarran", "ruannis", "maigor", "cannoch", "morvethan", "ardnamor"],
    "minecraft:is_taiga": ["ardveil", "dunross", "ardcarran"],
    "minecraft:is_mountain": ["sgorrachan", "dunross", "ionfarr"],
    "minecraft:is_hill": ["fearnmuir", "dunbarra", "ionfarr"],
    "minecraft:is_badlands": ["burning_isle"],
    "c:is_cold/overworld": ["fearnmuir", "dunbarra", "ardveil", "dunross", "sgorrachan", "ardcarran", "ruannis", "maigor", "cannoch"],
    "c:is_temperate/overworld": ["morvethan", "ionfarr", "ardnamor", "colvane", "tirwenn", "mar_raso", "abismo", "rio"],
    "c:is_hot/overworld": ["burning_isle"],
    "c:is_dry/overworld": ["burning_isle"],
    "c:is_wet/overworld": ["morvethan", "ionfarr", "ardnamor", "ruannis", "maigor", "cannoch"],
    "c:is_plains": ["colvane", "tirwenn"],
    "c:is_coniferous_tree": ["ardveil", "dunross", "ardcarran"],
    # ninguém faz spawn de estruturas vanilla
}

# ---------------------------------------------------------------- overrides de outros mods

# O mundo do servidor é o da seed 17 (Terralith), não o mapa do WorldPainter: ele gera os
# minérios normais e o kubejs/startup_scripts/terras_minerios.js troca por terra. Os biome
# modifiers que tiram minérios (zinco do Create, minérios vanilla, pedras listradas) deixariam
# os chunks novos sem minério nenhum. Eles ficam em docs/so_mapa_worldpainter/, só para o mapa.
OVERRIDES = {}


def write(rel, obj):
    p = OUT / "data" / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n")


def main():
    vanilla = Path(sys.argv[1]) / "minecraft"
    if not (vanilla / "worldgen/biome/plains.json").exists():
        sys.exit("passe a pasta data/ extraída do jar vanilla 1.21.1")
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    (OUT / "pack.mcmeta").write_text(json.dumps({"pack": {"pack_format": 48, "description": "Caeldun: biomas, minérios e regras"}}, indent=2) + "\n")
    for k, v in CONFIGURED.items():
        write(f"{NS}/worldgen/configured_feature/{k}.json", v)
    for k, v in PLACED.items():
        write(f"{NS}/worldgen/placed_feature/{k}.json", v)
    for rid, (land, tpl, t, d, ex) in REGIONS.items():
        write(f"{NS}/worldgen/biome/{rid}.json", build_biome(vanilla, rid, land, tpl, t, d, ex))
    for tag, ids in TAGS.items():
        ns, path = tag.split(":")
        write(f"{ns}/tags/worldgen/biome/{path}.json", {"replace": False, "values": [f"{NS}:{i}" for i in ids]})
    for rel, obj in OVERRIDES.items():
        write(rel, obj)
    print(f"ok: {len(REGIONS)} biomas, {len(PLACED)} placed features -> {OUT}")


if __name__ == "__main__":
    main()
