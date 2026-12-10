#!/usr/bin/env python3
"""Prepara um mapa exportado (WorldPainter ou o exportador do GPT) para o modpack.

1. Troca os biomas marcadores pelos caeldun:* conforme um JSON
   ({"minecraft:plains": "caeldun:tirwenn", ...}). Bioma sem mapeamento = erro,
   a não ser que já seja caeldun:*.
2. Com --status carvers, volta os chunks para o status "carvers": na primeira
   carga o próprio Minecraft roda a etapa de features dos biomas caeldun
   (nossos minérios, pedregulhos, grama, nascentes), depois luz, spawn e full.
   Relevo, cavernas e árvores do mapa ficam como estão.
3. Chama o fix_leveldat (fonte de biomas caeldun no level.dat).

Uso (servidor DESLIGADO, numa CÓPIA do mundo):
    python3 tools/converte_mapa.py MUNDO biomas_marcador.json [--status carvers]
"""
import gzip
import json
import os
import struct
import subprocess
import sys
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fix_leveldat import COMP, LIST, R, STR, read_payload, write_payload, wstr  # noqa: E402


def le_chunk(raw):
    r = R(raw)
    t = r.num(">b")
    nome = r.string()
    return t, nome, read_payload(r, t)


def grava_chunk(t, nome, root):
    return zlib.compress(struct.pack(">b", t) + wstr(nome) + write_payload(t, root))


def converte_chunk(root, mapa, status, faltando):
    for sec in root.get("sections", (LIST, (COMP, [])))[1][1]:
        bio = sec.get("biomes")
        if not bio:
            continue
        pal = bio[1]["palette"][1][1]
        for i, b in enumerate(pal):
            if b in mapa:
                pal[i] = mapa[b]
            elif not b.startswith("caeldun:"):
                faltando.add(b)
    if status:
        root["Status"] = (STR, "minecraft:" + status)
        # sem luz gravada: o jogo recalcula nas etapas seguintes
        root.pop("isLightOn", None)
        for s in root.get("sections", (LIST, (COMP, [])))[1][1]:
            s.pop("BlockLight", None)
            s.pop("SkyLight", None)


def converte_regiao(path, mapa, status, faltando):
    data = open(path, "rb").read()
    chunks = {}
    for i in range(1024):
        off = int.from_bytes(data[i * 4:i * 4 + 3], "big")
        if not off:
            continue
        o = off * 4096
        ln = struct.unpack(">i", data[o:o + 4])[0]
        comp = data[o + 4]
        raw = data[o + 5:o + 4 + ln]
        raw = zlib.decompress(raw) if comp == 2 else gzip.decompress(raw)
        t, nome, root = le_chunk(raw)
        converte_chunk(root, mapa, status, faltando)
        chunks[i] = grava_chunk(t, nome, root)
    # regrava o arquivo de região do zero
    header = bytearray(8192)
    corpo = bytearray()
    setor = 2
    for i, c in chunks.items():
        bloco = struct.pack(">ib", len(c) + 1, 2) + c
        bloco += b"\x00" * (-len(bloco) % 4096)
        n = len(bloco) // 4096
        header[i * 4:i * 4 + 4] = setor.to_bytes(3, "big") + bytes([n])
        header[4096 + i * 4:4096 + i * 4 + 4] = data[4096 + i * 4:4096 + i * 4 + 4]
        corpo += bloco
        setor += n
    with open(path, "wb") as f:
        f.write(header + corpo)
    return len(chunks)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    status = None
    if "--status" in sys.argv:
        status = sys.argv[sys.argv.index("--status") + 1]
        args.remove(status)
    if len(args) != 2:
        sys.exit(__doc__)
    mundo, mapa_json = args
    mapa = json.load(open(mapa_json))
    faltando = set()
    total = 0
    rdir = os.path.join(mundo, "region")
    for fn in sorted(os.listdir(rdir)):
        if fn.endswith(".mca"):
            total += converte_regiao(os.path.join(rdir, fn), mapa, status, faltando)
    if faltando:
        sys.exit(f"ERRO: biomas sem mapeamento: {sorted(faltando)} (arquivos já alterados: refaça a partir da cópia)")
    print(f"{total} chunks convertidos" + (f", status -> {status}" if status else ""))
    subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "fix_leveldat.py"),
                    os.path.join(mundo, "level.dat")], check=True)


if __name__ == "__main__":
    main()
