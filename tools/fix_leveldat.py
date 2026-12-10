#!/usr/bin/env python3
"""Põe os 18 biomas caeldun:* na fonte de biomas do overworld de um level.dat.

Por quê: o Minecraft só roda as features (nossos minérios, geodos, pedregulhos) de
biomas que estão na fonte de biomas da dimensão. Um mapa do WorldPainter grava os
biomas nos chunks, mas o level.dat dele aponta para a fonte vanilla — aí os chunks
marcados com Populate não recebem minério nenhum.

Uso (com o servidor DESLIGADO):
    python3 tools/fix_leveldat.py caminho/do/mundo/level.dat

Faz backup em level.dat.antes-caeldun. Sem dependências: lê/grava NBT na mão.
"""
import gzip
import shutil
import struct
import sys

BIOMAS = [
    "fearnmuir", "dunbarra", "burning_isle", "ardveil", "dunross", "sgorrachan",
    "ardcarran", "ruannis", "maigor", "cannoch", "colvane", "tirwenn",
    "morvethan", "ionfarr", "ardnamor", "mar_raso", "abismo", "rio",
]

# ---- NBT mínimo: guarda (tipo, valor) para poder regravar igual ----
END, BYTE, SHORT, INT, LONG, FLOAT, DOUBLE, BARR, STR, LIST, COMP, IARR, LARR = range(13)
FMT = {BYTE: ">b", SHORT: ">h", INT: ">i", LONG: ">q", FLOAT: ">f", DOUBLE: ">d"}


class R:
    def __init__(self, b):
        self.b, self.i = b, 0

    def take(self, n):
        v = self.b[self.i:self.i + n]
        self.i += n
        return v

    def num(self, f):
        return struct.unpack(f, self.take(struct.calcsize(f)))[0]

    def string(self):
        return self.take(self.num(">H")).decode("utf-8")


def read_payload(r, t):
    if t in FMT:
        return r.num(FMT[t])
    if t == BARR:
        return r.take(r.num(">i"))
    if t == STR:
        return r.string()
    if t == LIST:
        et, n = r.num(">b"), r.num(">i")
        return (et, [read_payload(r, et) for _ in range(n)])
    if t == COMP:
        out = {}
        while True:
            ct = r.num(">b")
            if ct == END:
                return out
            name = r.string()
            out[name] = (ct, read_payload(r, ct))
    if t == IARR:
        return [r.num(">i") for _ in range(r.num(">i"))]
    if t == LARR:
        return [r.num(">q") for _ in range(r.num(">i"))]
    raise ValueError(f"tag desconhecida {t}")


def wstr(s):
    b = s.encode("utf-8")
    return struct.pack(">H", len(b)) + b


def write_payload(t, v):
    if t in FMT:
        return struct.pack(FMT[t], v)
    if t == BARR:
        return struct.pack(">i", len(v)) + v
    if t == STR:
        return wstr(v)
    if t == LIST:
        et, items = v
        if not items:
            et = END
        return struct.pack(">bi", et, len(items)) + b"".join(write_payload(et, x) for x in items)
    if t == COMP:
        out = b"".join(struct.pack(">b", ct) + wstr(k) + write_payload(ct, cv) for k, (ct, cv) in v.items())
        return out + b"\x00"
    if t == IARR:
        return struct.pack(">i", len(v)) + b"".join(struct.pack(">i", x) for x in v)
    if t == LARR:
        return struct.pack(">i", len(v)) + b"".join(struct.pack(">q", x) for x in v)
    raise ValueError(t)


def comp(**kv):
    return (COMP, kv)


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    path = sys.argv[1]
    raw = gzip.decompress(open(path, "rb").read())
    r = R(raw)
    root_type = r.num(">b")
    root_name = r.string()
    root = read_payload(r, root_type)

    try:
        dims = root["Data"][1]["WorldGenSettings"][1]["dimensions"][1]
        gen = dims["minecraft:overworld"][1]["generator"][1]
    except KeyError as e:
        sys.exit(f"level.dat sem o campo esperado: {e}")

    antes = gen.get("biome_source", (COMP, {}))[1].get("type", (STR, "?"))[1]
    gen["biome_source"] = comp(
        type=(STR, "minecraft:checkerboard"),
        scale=(INT, 2),
        biomes=(LIST, (STR, ["caeldun:" + b for b in BIOMAS])),
    )

    shutil.copy2(path, path + ".antes-caeldun")
    data = struct.pack(">b", root_type) + wstr(root_name) + write_payload(root_type, root)
    with open(path, "wb") as f:
        f.write(gzip.compress(data))
    print(f"fonte de biomas do overworld: {antes} -> checkerboard com {len(BIOMAS)} biomas caeldun")
    print(f"backup: {path}.antes-caeldun")


if __name__ == "__main__":
    main()
