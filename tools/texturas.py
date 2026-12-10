#!/usr/bin/env python3
"""Gera as texturas dos itens do Settlers que nenhum mod do pack tem.

Tudo sai de texturas vanilla 1.21.1, recoloridas (mapa de gradiente pela
luminosidade, sem anti-aliasing) ou com poucos pixels editados. Nada vem da
arte do servidor Settlers.

uso: python3 tools/texturas.py <pasta assets/minecraft/textures do client.jar>
saída: pack/overrides/kubejs/assets/caeldun/textures/
"""
import colorsys
import sys
from pathlib import Path

from PIL import Image

VAN = Path(sys.argv[1])
OUT = Path(__file__).resolve().parent.parent / 'pack/overrides/kubejs/assets/caeldun/textures'


def hexc(s):
    s = s.lstrip('#')
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))


def ramp(*cs):
    return [hexc(c) for c in cs]


def load(path):
    return Image.open(VAN / f'{path}.png').convert('RGBA')


def save(img, path):
    p = OUT / f'{path}.png'
    p.parent.mkdir(parents=True, exist_ok=True)
    img.save(p)
    GERADAS.append(path)


GERADAS = []


def lum(c):
    return 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]


def hsv(c):
    return colorsys.rgb_to_hsv(c[0] / 255, c[1] / 255, c[2] / 255)


def todos(c):
    return True


def matiz(h0, h1, smin=0.15):
    """Máscara por matiz em graus (h0..h1, pode dar a volta em 360)."""
    def f(c):
        h, s, v = hsv(c)
        h *= 360
        dentro = h0 <= h <= h1 if h0 <= h1 else (h >= h0 or h <= h1)
        return dentro and s >= smin
    return f


CIANO = matiz(150, 215, 0.12)  # pixels "de diamante"


def gmap(img, cores, mask=todos):
    """Troca a paleta: cada pixel vira a cor da rampa na mesma posição de brilho."""
    img = img.copy()
    px = img.load()
    w, h = img.size
    alvo = [(x, y) for y in range(h) for x in range(w)
            if px[x, y][3] and mask(px[x, y][:3])]
    if not alvo:
        raise ValueError('máscara vazia')
    ls = [lum(px[x, y]) for x, y in alvo]
    lo, hi = min(ls), max(ls)
    n = len(cores)
    for (x, y), l in zip(alvo, ls):
        t = 0 if hi == lo else (l - lo) / (hi - lo)
        r, g, b = cores[min(n - 1, int(t * n))]
        px[x, y] = (r, g, b, px[x, y][3])
    return img


def pontos(img, cor, *xy):
    img = img.copy()
    px = img.load()
    for x, y in xy:
        px[x, y] = hexc(cor) + (255,)
    return img


def pocao(base, cor, liquido='item/potion_overlay'):
    """Garrafa vanilla com o líquido tingido."""
    over = load(liquido)
    garrafa = load(base)
    po = over.load()
    c = hexc(cor)
    for y in range(16):
        for x in range(16):
            r, g, b, a = po[x, y]
            if a:
                po[x, y] = (r * c[0] // 255, g * c[1] // 255, b * c[2] // 255, a)
    garrafa.alpha_composite(over)
    return garrafa


def balde(cores):
    """Balde d'água com o líquido (pixels azuis) recolorido."""
    return gmap(load('item/water_bucket'), cores, matiz(185, 250, 0.2))


# ---------------------------------------------------------------- peixes
PEIXES = {
    # id: (base crua, rampa crua, base cozida, rampa cozida)
    'trout': ('cod', ramp('2e3020', '56603a', '7d8a52', 'b0a070', 'd9a49a', 'efd8c4'),
              'cooked_cod', ramp('3b2615', '6e4a2a', 'a07044', 'c99a64', 'e8c792')),
    'pike': ('cod', ramp('1f2a17', '3c5227', '5e7a35', '8ea04d', 'c4c97a', 'e6e3b0'),
             'cooked_cod', ramp('35230f', '5e4022', '8f6a3c', 'bd9860', 'e0c58f')),
    'perch': ('cod', ramp('2a2a10', '5a5a1c', '8c8a2a', 'c2b640', 'e8d070', 'f0e0b0'),
              'cooked_cod', ramp('3a2410', '704622', 'a2703a', 'cfa060', 'ecce94')),
    'mackerel': ('salmon', ramp('101c2c', '1f3a5c', '2f6188', '5a93a8', 'a9c9c8', 'e6eee8'),
                 'cooked_salmon', ramp('2c1a12', '5a3424', '8a5a3c', 'b88a62', 'dcc09a')),
    'wrasse': ('tropical_fish', ramp('2a1028', '6a2050', 'b04a3a', 'e08a2a', '4ab0c0', 'f0e0a0'),
               'cooked_cod', ramp('3a1e12', '6e3a24', 'a0603a', 'cc9060', 'eac39a')),
    'gurnard': ('salmon', ramp('2c0c0c', '5e1616', '922622', 'c4463a', 'e08a6a', 'f4d2b4'),
                'cooked_salmon', ramp('3a160e', '6a2c1c', '9c4a2e', 'c87a50', 'e8b48a')),
    'dogfish': ('cod', ramp('1c1a18', '3a3632', '5e5850', '8a8274', 'b4ab98', 'dcd4c2'),
                'cooked_cod', ramp('2e2418', '584634', '86704e', 'b49e78', 'd8c8a6')),
}
for nome, (b1, r1, b2, r2) in PEIXES.items():
    save(gmap(load(f'item/{b1}'), r1), f'item/raw_{nome}')
    save(gmap(load(f'item/{b2}'), r2), f'item/cooked_{nome}')

# ---------------------------------------------------------------- carnes
CARNES = {
    'squid_meat': ('beef', ramp('3c2e48', '7a6a8a', 'b8a8c0', 'dcd0dc', 'f4eef0'),
                   'cooked_beef', ramp('3e2c24', '7a5a44', 'b08a66', 'd6b88e', 'eedcb8')),
    'snail_meat': ('beef', ramp('2a2418', '4e4430', '766a48', 'a09466', 'c8bc90'),
                   'cooked_beef', ramp('2a1a10', '4e3220', '764e30', '9c7046', 'c09a6a')),
    'bullfrog_meat': ('chicken', ramp('3a2c2a', '7a5a54', 'c08e84', 'e6bcb0', 'f6e2d8'),
                      'cooked_chicken', ramp('3a2410', '6e4422', 'a06c3a', 'cc9a5e', 'eccc94')),
    'horse_meat': ('beef', ramp('240808', '4a1010', '7a1c1c', 'a63030', 'cc6a5a', 'e8b0a0'),
                   'cooked_beef', ramp('1c100a', '3a2214', '5c3820', '84542e', 'ac7a48')),
}
for nome, (b1, r1, b2, r2) in CARNES.items():
    save(gmap(load(f'item/{b1}'), r1), f'item/raw_{nome}')
    save(gmap(load(f'item/{b2}'), r2), f'item/cooked_{nome}')

# ---------------------------------------------------------------- despensa
save(gmap(load('item/bread'), ramp('4a3a26', '8a7454', 'b8a27c', 'd8c8a2', 'ece2c8')), 'item/hardtack')
save(gmap(load('item/sugar'), ramp('6a7078', 'a8b0b8', 'd4dade', 'f2f6f8')), 'item/salt')
leite = load('item/milk_bucket')
save(gmap(leite, ramp('b8a66a', 'd8c890', 'efe4b8', 'faf4dc'),
          lambda c: lum(c) > 200 and hsv(c)[1] < 0.12), 'item/curdled_milk')
save(balde(ramp('1c3a3a', '2e5c58', '4a8078', '7aa8a0', 'b4d0c8')), 'item/salt_water_bucket')

# ---------------------------------------------------------------- lavoura
POLPA = ramp('8a6a2a', 'c8a048', 'e8cc78', 'f6e6b0')  # abóbora-marrow por dentro
VERMELHO = matiz(330, 25, 0.3)
save(gmap(load('item/melon_slice'), POLPA, VERMELHO), 'item/marrow_chunk')
save(gmap(load('item/glistering_melon_slice'), POLPA, VERMELHO), 'item/glistering_marrow')
save(gmap(load('item/melon_seeds'), ramp('5a4a2a', 'a89060', 'e0cfa0', 'f4ecd2')), 'item/marrow_seeds')
save(gmap(load('item/nether_wart'), ramp('243020', '43573a', '6a8060', '98aa8c', 'c4ccb8')), 'item/mugwort')
save(gmap(load('item/bamboo'), ramp('2e1e12', '5a3e24', '86603a', 'ae8656', 'd0ae7e')), 'item/hazel')
save(gmap(load('item/mangrove_propagule'),  # tons escuros = casca vermelha, claros = folha
          ramp('3a1410', '6a2418', '8e3a22', '5e7a3a', '86a85a', 'b0c880')), 'item/red_willow_cutting')
save(gmap(load('item/stick'), ramp('241a10', '3e3018', '5c4a24', '6c6a2c', '8a8a3a')), 'item/grapevine_cutting')
uvas = load('item/sweet_berries')
save(gmap(uvas, ramp('1c0c2a', '3a1a52', '5e2e80', '8a52a8', 'b88cd0'), VERMELHO), 'item/grapes')
save(gmap(uvas, ramp('2a0810', '4e1020', '7a1a30', 'a8304a', 'cc6a7a'), VERMELHO), 'item/red_grapes')
save(gmap(uvas, ramp('3a4410', '6a7a20', '9aac3a', 'c6d266', 'e8eea8'), VERMELHO), 'item/white_grapes')

# ---------------------------------------------------------------- braeleaf
cacau = load('item/cocoa_beans')
save(gmap(cacau, ramp('1e2c12', '34501c', '50742a', '74983e', 'a6c066')), 'item/braeleaf')
save(gmap(cacau, ramp('2e1c0c', '553416', '82561e', 'aa7c30', 'cca456')), 'item/cured_braeleaf')
rolo = gmap(load('item/stick'), ramp('6a5e4a', 'b0a68e', 'ddd4c0', 'f4efe4'))
rolo = pontos(rolo, '6a4a24', (12, 3), (13, 2))  # ponta de fumo
save(rolo, 'item/braeleaf_roll')
save(pontos(pontos(rolo, 'c83a14', (12, 3)), 'ffb02a', (13, 2)), 'item/lit_braeleaf_roll')  # brasa

# ---------------------------------------------------------------- cervejaria
SLURRIES = {
    'grain': ramp('3c3218', '6a5a2e', '9a8648', 'c4b06a', 'e0d098'),
    'white': ramp('6e6a5c', 'a8a290', 'd0cab6', 'ece6d4', 'faf6ec'),
    'golden': ramp('5a3c06', '946410', 'c8921c', 'e8b838', 'f6dc7a'),
    'red': ramp('3a0a0a', '6a1414', '962424', 'b84434', 'd8765a'),
    'brown': ramp('24160a', '462a14', '6a4220', '8c5c30', 'ae7e4c'),
    'dark': ramp('0e0a08', '1e1612', '30241c', '44362a', '5e4c3a'),
}
for nome, r in SLURRIES.items():
    save(balde(r), f'item/{nome}_slurry')
save(pocao('item/potion', 'e8d27a'), 'item/light_wine')
save(pocao('item/potion', '7a1430'), 'item/wine')
molotov = pocao('item/splash_potion', 'e07a1a')
molotov = pontos(molotov, 'd8d0b8', (8, 1), (8, 2), (9, 1))  # pano no gargalo
molotov = pontos(molotov, 'ff8a1c', (9, 0))
save(molotov, 'item/molotov_cocktail')

# ---------------------------------------------------------------- diamondium
# Violeta-azulado: lê como "parente do diamante" sem confundir com ele.
DIAM = ramp('140c30', '2a1c62', '43349a', '5c5ccc', '7c8fe6', 'a8c4f4', 'dcecff')
for f in ('sword', 'axe', 'pickaxe', 'shovel', 'hoe',
          'helmet', 'chestplate', 'leggings', 'boots', 'horse_armor'):
    save(gmap(load(f'item/diamond_{f}'), DIAM, CIANO), f'item/diamondium_{f}')
save(gmap(load('item/diamond'), DIAM), 'item/diamondium_ingot')  # o ícone do lingote do servidor é o diamante
save(gmap(load('item/netherite_scrap'), DIAM), 'item/diamondium_scrap')

# lança: cabo do graveto vanilla esticado na diagonal + ponta de diamondium
lanca = Image.new('RGBA', (16, 16))
lp = lanca.load()
cabo = [hexc(c) + (255,) for c in ('28190a', '493615', '684e25', '896739')]
for i in range(11):           # cabo de (1,14) até (11,4)
    x, y = 1 + i, 14 - i
    lp[x, y] = cabo[2]
    lp[x + 1, y] = cabo[3] if i % 3 else cabo[1]
    if i < 10:
        lp[x, y + 1] = cabo[0]
ponta = [(12, 3), (13, 2), (14, 1), (11, 2), (12, 1), (13, 3), (14, 4), (12, 2), (13, 1), (11, 4)]
claro = {(12, 2), (13, 1), (12, 1)}
for xy in ponta:
    lp[xy] = DIAM[5 if xy in claro else (1 if xy in {(11, 2), (14, 4), (11, 4)} else 3)] + (255,)
lp[14, 0] = DIAM[6] + (255,)
lp[15, 1] = DIAM[1] + (255,)
save(lanca, 'item/diamondium_spear')

save(gmap(load('block/diamond_ore'), DIAM, CIANO), 'block/diamondium_ore')
save(gmap(load('block/deepslate_diamond_ore'), DIAM, CIANO), 'block/deepslate_diamondium_ore')
save(gmap(load('block/diamond_block'), DIAM), 'block/diamondium_block')
for camada in (1, 2):
    save(gmap(load(f'models/armor/diamond_layer_{camada}'), DIAM, CIANO),
         f'models/armor/diamondium_layer_{camada}')
save(gmap(load('entity/horse/armor/horse_armor_diamond'), DIAM, CIANO),
     'entity/horse/armor/horse_armor_diamondium')

# ---------------------------------------------------------------- outros
save(gmap(load('item/ghast_tear'), ramp('1a3a4a', '2e6a80', '58a4b8', '9cd8e4', 'e0fbff')), 'item/crystalline_tear')
save(gmap(load('item/slime_ball'), ramp('5a4a48', '8e7a74', 'bca8a0', 'dccac2', 'f2e8e2')), 'item/blubber')
save(gmap(load('block/sand'), ramp('2a2418', '3e3624', '524830', '665a3e')), 'block/bog_sand')
save(gmap(load('block/packed_mud'), ramp('5c4026', '80603a', 'a07e50', 'bca070', 'd4bc8e')), 'block/cob')

FLORES = {
    'lesser_celandine': ('dandelion', ramp('6a5000', 'c09a00', 'f0d010', 'fff070'), matiz(40, 70)),
    'foxglove': ('allium', ramp('4a1440', '8a2a78', 'c058a8', 'e8a0d4'), matiz(260, 330)),
    'wood_anemone': ('oxeye_daisy', ramp('a8a8b4', 'd8d8e4', 'f4f2f8', 'ffffff'), lambda c: hsv(c)[1] < 0.15),
    'bluebell': ('blue_orchid', ramp('1a1a5a', '343c9a', '5464c8', '8e9cec'), matiz(170, 250)),
    'thrift': ('pink_tulip', ramp('6a2048', 'b04a80', 'e07ab0', 'f8bede'), matiz(270, 300, 0.05)),
}
for nome, (base, r, m) in FLORES.items():
    save(gmap(load(f'block/{base}'), r, m), f'item/{nome}')

print(len(GERADAS), 'texturas em', OUT)
