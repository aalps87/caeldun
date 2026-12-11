#!/usr/bin/env python3
"""Livro de quests do Caeldun (FTB Quests): um guia em abas do que não é vanilla.

Uso: python3 tools/gen_quests.py [pasta de mods para conferir os ícones]
Gera pack/overrides/config/ftbquests/quests/ (data, capítulos e lang/pt_br.snbt).
Não edite os .snbt à mão: mude o texto aqui e rode de novo.

Formato: FTB Quests 2101 (1.21.1). Os textos ficam em lang/<locale>.snbt com chaves
"<tipo>.<ID hex>.<campo>"; o fallback_locale é pt_br, então quem joga em inglês vê o mesmo texto.
Todas as quests são só leitura: uma tarefa de marcar ("checkmark"), sem recompensa.
Os IDs saem de um hash do nome, então o progresso dos jogadores sobrevive a uma nova geração.
"""
import hashlib
import json
import shutil
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "pack" / "overrides" / "config" / "ftbquests" / "quests"
LOCALE = "pt_br"


def hid(*parts):
    """ID estável de 64 bits, em hex maiúsculo como o FTB Quests grava."""
    n = int.from_bytes(hashlib.sha256("/".join(parts).encode()).digest()[:8], "big") & 0x7FFFFFFFFFFFFFFF
    return f"{max(n, 0x100):016X}"


# ---------------------------------------------------------------- SNBT mínimo
def snbt(v, ind=0):
    pad, pad2 = "\t" * ind, "\t" * (ind + 1)
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, int):
        return str(v)
    if isinstance(v, float):
        return f"{v}d"
    if isinstance(v, str):
        return json.dumps(v, ensure_ascii=False)
    if isinstance(v, list):
        if not v:
            return "[ ]"
        return "[\n" + "\n".join(pad2 + snbt(x, ind + 1) for x in v) + "\n" + pad + "]"
    if isinstance(v, dict):
        if not v:
            return "{ }"
        return "{\n" + "\n".join(f"{pad2}{k}: {snbt(x, ind + 1)}" for k, x in v.items()) + "\n" + pad + "}"
    raise TypeError(v)


# ---------------------------------------------------------------- conteúdo
# Cada capítulo: (arquivo, título, ícone, subtítulo, [quests])
# Cada quest: (chave, título, ícone, subtítulo, [linhas]). "" é linha em branco.
# Cores: &e amarelo, &6 dourado, &a verde, &c vermelho, &b azul, &7 cinza, &l negrito, &r normal.
C = []

C.append(("bem_vindo", "Bem-vindo ao Caeldun", "minecraft:filled_map",
          "Comece por aqui: o que muda em relação ao Minecraft que você conhece.", [
    ("caeldun", "O que é o Caeldun", "minecraft:filled_map", "Um mundo de terras que precisam umas das outras", [
        "O Caeldun é um servidor inspirado no &6Settlers&r, com &6Create&r no centro.",
        "",
        "O mapa foi feito à mão: &e5 terras&r separadas por um &9abismo&r de mar fundo. Cada terra tem minérios, plantações e bichos diferentes. &lNenhuma terra é autossuficiente&r: para crescer você vai precisar comerciar, se aliar ou guerrear.",
        "",
        "Este livro explica só o que &enão é vanilla&r. Cada aba é um assunto. Marque as quests que você já leu para acompanhar o progresso.",
    ]),
    ("terras", "As 5 terras", "minecraft:compass", "Onde fica cada uma", [
        "Cada terra é uma ilha grande. Os números são o centro dela (x, z):",
        "",
        "&6Breadbasket&r: perto do meio do mapa, em &71600, 3470&r. Cobre, esmeralda e o trigo.",
        "",
        "&5Spiderholme Isles&r: ao norte, em &7620, -1880&r. Lápis, zinco e abóbora.",
        "",
        "&fOuter Isles&r: a oeste, em &7-4200, 2540&r. Ouro, diamante e redstone.",
        "",
        "&bNorthlands&r: a leste, em &76590, 5350&r. Carvão e quartzo.",
        "",
        "&aRainlands&r: bem ao sudoeste, em &7-4600, 9340&r. Ferro.",
        "",
        "Você pertence à terra cujo centro está &emais perto&r de onde você está.",
    ]),
    ("onde_estou", "Onde eu estou?", "minecraft:spyglass", "O nome da terra aparece na tela", [
        "Quando você entra numa terra (ou entra no servidor), o &enome dela aparece no meio da tela&r, com o que ela produz.",
        "",
        "Segure uma &ebússola&r ou um &emapa&r na mão para ver a terra e as suas coordenadas na barra acima do inventário.",
        "",
        "O bioma do &eF3&r é o do Minecraft normal e não diz em que terra você está.",
    ]),
    ("regras_gerais", "O que foi tirado do vanilla", "minecraft:barrier", "Regras que valem para todo mundo", [
        "&cSem Mending e sem Looting&r: não aparecem na mesa de encantamento, nos aldeões nem no loot. O conserto por moedas do Lightman's também foi tirado.",
        "",
        "&cSem End&r: o olho do ender não tem receita.",
        "",
        "&cSem minérios vanilla espalhados&r: cada terra tem os seus (veja a aba &eTerras e recursos&r).",
        "",
        "&cSem dungeons&r (salas de spawner) e sem saqueadores (pillagers).",
        "",
        "&cMoer e lavar no Create não dá bônus&r: veja a aba &eCreate&r.",
    ]),
    ("ferramentas", "Ferramentas de interface", "minecraft:book", "EMI, Jade, voz e mapa", [
        "&eEMI&r (a lista de itens do lado do inventário): passe o mouse num item e aperte &eR&r para ver a receita ou &eU&r para ver onde ele é usado. É a resposta para quase todo \"como eu faço X?\".",
        "",
        "&eJade&r: a caixinha no topo da tela mostra o bloco ou bicho que você está olhando e de que mod ele vem.",
        "",
        "&eSimple Voice Chat&r: chat de voz por proximidade. A tecla &eV&r abre o menu de voz.",
        "",
        "&eBlueMap&r: o servidor tem um mapa 3D no navegador. Pergunte o endereço para o admin.",
    ]),
]))

C.append(("sobrevivencia", "Sobrevivência", "minecraft:potion",
          "Sede, peso, dieta, comida que estraga, tochas e morte.", [
    ("sede", "Sede", "minecraft:potion", "Tough as Nails, só a sede", [
        "Além da fome, você tem uma barra de &bsede&r. Ela cai quando você se cansa (correr, pular, quebrar blocos).",
        "",
        "&cCom sede você não corre e a vida não regenera.&r",
        "",
        "Dá para beber direto da fonte: &eagache e clique com a mão vazia na água&r. Cada gole mata pouca sede, então carregue garrafas de água para a viagem.",
        "",
        "A &7temperatura&r do Tough as Nails está &cdesligada&r: frio e calor não te machucam.",
    ]),
    ("peso", "Peso", "minecraft:chest", "Encumbered", [
        "Tudo o que você carrega pesa. Quanto mais pesado, mais lento você anda.",
        "",
        "&eAcima de 50&r de peso você já sente. &cAcima de 100&r fica muito lento, não consegue correr direito e afunda na água.",
        "",
        "Para mover muita coisa, use &ecavalos, burros, mulas, carroças e navios&r, ou deixe o Create transportar para você.",
    ]),
    ("dieta", "Dieta", "minecraft:golden_carrot", "Diet: variar a comida dá bônus", [
        "A comida é dividida em grupos: &afrutas&r, &egrãos&r, &cproteínas&r, &2vegetais&r e &daçúcares&r.",
        "",
        "Comer de todos os grupos dá bônus. Comer sempre a mesma coisa faz os grupos caírem e tira esses bônus.",
        "",
        "O botão da dieta fica na tela do inventário. A dica do item (tooltip) mostra a que grupo ele pertence.",
    ]),
    ("estraga", "Comida estraga", "minecraft:rotten_flesh", "Spoiled", [
        "Comida &cestraga com o tempo&r e vira carne podre. A dica do item mostra quanto falta.",
        "",
        "Fora da despensa, a comida dura &c1 dia&r. Pilhas de idades diferentes não se juntam.",
        "",
        "Na despensa ela dura mais: &e2 dias&r num &earmário&r (Farmer's Delight) e &e4 dias&r num &ebarril&r.",
        "",
        "Plante, crie animais e mantenha a despensa cheia: estocar demais ainda estraga.",
    ]),
    ("tochas", "Tochas apagam", "minecraft:torch", "Simple Burnout Torch", [
        "&cA tocha comum apaga sozinha&r com o tempo e vira uma tocha apagada, sem luz.",
        "",
        "Para reacender, clique nela com uma &epederneira&r (ou outro acendedor). O acendedor é gasto.",
        "",
        "&aLanternas&r e outras fontes de luz não apagam. Para iluminar a base de vez, use lanternas.",
    ]),
    ("morte", "Quando você morre", "minecraft:skeleton_skull", "Corpse", [
        "Seus itens não se espalham no chão: ficam num &ecorpo&r deitado onde você morreu. Clique nele para pegar tudo de volta.",
        "",
        "&cQualquer pessoa pode abrir o seu corpo.&r Volte rápido, ou leve amigos.",
        "",
        "Depois de um tempo o corpo vira esqueleto, mas os itens continuam lá. Ele não cai no vazio e a lava não o destrói.",
    ]),
]))

C.append(("terras_recursos", "Terras e recursos", "minecraft:iron_pickaxe",
          "Cada terra tem os seus minérios e bichos.", [
    ("geral", "Minério depende da terra", "minecraft:raw_iron", "O mapa decide o que você minera", [
        "Os minérios vanilla &cnão&r aparecem do jeito normal. Em todas as terras tem só um pouco de &7carvão, cobre e ferro&r, o suficiente para começar.",
        "",
        "O resto depende de onde você cava. Leia as próximas quests ou consulte esta lista:",
        "",
        "&bNorthlands&r: carvão, quartzo, ferro, ametista",
        "&bArdcarran&r: tudo das Northlands, mais lápis e esmeralda",
        "&aRainlands&r: muito ferro",
        "&6Breadbasket&r: cobre e esmeralda",
        "&5Spiderholme&r: zinco e lápis",
        "&fOuter Isles&r: ouro, diamante e redstone",
    ]),
    ("northlands", "Northlands: carvão e quartzo", "minecraft:quartz", "A única fonte de quartzo", [
        "&bCarvão&r em abundância, mais ainda nas montanhas (acima de Y 136).",
        "",
        "&bQuartzo&r em pedra comum, entre Y -48 e 128, com mais perto de Y 40. &eÉ o único lugar do mundo com quartzo&r, e o Create precisa dele para a era industrial.",
        "",
        "Também tem ferro e geodos de ametista.",
        "",
        "&bArdcarran&r (a península no nordeste) ainda tem &9lápis&r (abaixo de Y 64) e &aesmeralda&r.",
    ]),
    ("rainlands", "Rainlands: ferro", "minecraft:iron_ingot", "O ferro mora nas montanhas", [
        "As Rainlands são a terra do &fferro&r.",
        "",
        "A maior parte fica &edentro das montanhas&r, com o pico perto de Y 232. Em Ionfarr as montanhas são altas e muito ricas.",
        "",
        "Também tem ferro em profundidade normal (por volta de Y 88) e no fundo (perto de Y 16).",
    ]),
    ("breadbasket", "Breadbasket: cobre e esmeralda", "minecraft:copper_ingot", "Cobre até na superfície", [
        "&6Cobre&r em veios grandes, com mais perto de Y 48.",
        "",
        "Tem até &epedregulhos de cobre na superfície&r, mais ou menos um a cada 12 chunks.",
        "",
        "&aEsmeralda&r, com mais perto de Y 92. A esmeralda é a moeda dos recrutas (aba &eGuildas, terras e guerra&r).",
    ]),
    ("spiderholme", "Spiderholme: zinco e lápis", "create:raw_zinc", "O único zinco do mundo", [
        "&5Zinco&r do Create, entre Y -63 e 70. &eÉ o único lugar do mundo com zinco.&r Sem zinco não tem latão, e sem latão não tem a era industrial do Create.",
        "",
        "Também tem &9lápis&r perto de Y 0.",
    ]),
    ("outer_isles", "Outer Isles: ouro, diamante e redstone", "minecraft:diamond", "Fundo, frio e valioso", [
        "&eOuro&r no fundo (abaixo de Y 32, com mais perto de Y -16).",
        "",
        "&bDiamante&r abaixo de Y 16, com mais perto de Y -24.",
        "",
        "&cRedstone&r abaixo de Y 15.",
        "",
        "Valem para Fearnmuir, Dunbarra e a Burning Isle.",
    ]),
    ("burning_isle", "Burning Isle", "minecraft:blaze_rod", "A ilha de fogo", [
        "Ilha vulcânica sozinha no sudoeste, cercada de abismo e de falésias de uns 60 blocos. Não chove e não tem água doce: leve água.",
        "",
        "Tem magma, blackstone e os minérios das Outer Isles.",
        "",
        "&cOs blazes só nascem aqui.&r Sem vara de blaze não tem blaze burner, e sem blaze burner não tem artilharia nem a parte quente do Create.",
    ]),
    ("bichos", "Bichos por terra", "minecraft:white_wool", "Ovelha não está em todo lugar", [
        "&fOvelhas&r só nascem nas Outer Isles (Fearnmuir e Dunbarra) e nas montanhas de Sgorrachan e Ionfarr. Lã é mercadoria.",
        "",
        "&cBlazes&r só na Burning Isle.",
        "",
        "Os outros bichos (do vanilla e do &eNaturalist&r) seguem o clima de cada região.",
    ]),
    ("bateia", "Bateia", "minecraft:bowl", "Gold Panning", [
        "Com a &ebateia&r você peneira cascalho e areia na água e tira &6pepitas&r e sílex.",
        "",
        "Como lavar e moer no Create não dá bônus aqui, a bateia é o jeito de conseguir pepitas sem minerar. Veja a receita no EMI.",
    ]),
]))

C.append(("agricultura", "Agricultura e estações", "minecraft:wheat",
          "O que planta onde, e quando.", [
    ("estacoes", "Estações", "minecraft:clock", "Serene Seasons", [
        "O ano tem &aprimavera, &everão, &6outono e &binverno&r, cada um dividido em início, meio e fim.",
        "",
        "&eCada estação dura 2 dias reais&r, e o ano inteiro dura 8. O tempo passa mesmo com ninguém online.",
        "",
        "A cor da grama e das folhas muda, a chuva muda, e no inverno pode nevar e congelar.",
        "",
        "Para saber a estação, faça um &ecalendário&r (receita no EMI).",
    ]),
    ("planta_estacao", "Planta tem estação", "minecraft:carrot", "Fora de época cresce devagar", [
        "Cada planta tem as estações em que cresce bem. A dica do item da semente mostra quais são.",
        "",
        "&cFora da estação ela cresce devagar.&r Plante na época certa.",
    ]),
    ("planta_terra", "Planta tem terra", "minecraft:wheat_seeds", "O que cresce em cada lugar", [
        "Além da estação, &ecada planta só cresce em certas terras&r:",
        "",
        "&6Trigo&r: Breadbasket. Nas Rainlands quase não cresce.",
        "&6Cenoura, cana-de-açúcar e melancia&r: só Breadbasket.",
        "&6Abóbora&r: só Spiderholme.",
        "&6Batata e beterraba&r: em todas as terras. Nas Outer Isles crescem bem devagar.",
        "&6Plantações dos mods&r (Farmer's Delight etc.): só Breadbasket.",
        "",
        "&cNa Burning Isle nada cresce.&r",
        "",
        "Frutinhas, cacto, bambu e kelp não seguem essa regra.",
    ]),
    ("ceu_aberto", "Céu aberto e mais devagar", "minecraft:glass", "Nada de fazenda no subsolo", [
        "Plantações &cprecisam de céu aberto&r. Fazenda no subsolo ou debaixo de telhado não cresce.",
        "",
        "Mesmo no lugar certo, tudo cresce &cmais ou menos 30% mais devagar&r que no vanilla.",
        "",
        "Resultado: comida vira comércio. O Breadbasket é o celeiro do mundo.",
    ]),
    ("farmers_delight", "Cozinha", "farmersdelight:cooking_pot", "Farmer's Delight", [
        "O &eFarmer's Delight&r traz panela, frigideira, tábua de corte e dezenas de pratos.",
        "",
        "Prato elaborado alimenta mais e conta para vários grupos da dieta ao mesmo tempo.",
    ]),
    ("cervejaria", "Cervejaria", "minecraft:honey_bottle", "Brewery e Brewin' and Chewin'", [
        "Dá para fazer &ecerveja, cidra, hidromel&r e outras bebidas, além de queijos e petiscos.",
        "",
        "Os equipamentos e as receitas estão no EMI. Bebida é ótima mercadoria.",
    ]),
]))

C.append(("create", "Create", "create:cogwheel",
          "Máquinas movidas a rotação. O coração do Caeldun.", [
    ("ponder", "Aprenda com o Ponder", "create:goggles", "O Create se explica sozinho", [
        "Passe o mouse em qualquer item do Create e &esegure W&r. Abre o &ePonder&r: uma animação que mostra como a peça funciona.",
        "",
        "É o melhor tutorial do Create. Use sempre.",
    ]),
    ("rotacao", "Rotação", "create:water_wheel", "De onde vem a força", [
        "Tudo no Create roda. A força vem de &eroda d'água, moinho de vento&r e mais tarde de motores a vapor.",
        "",
        "Eixos e engrenagens levam a rotação até as máquinas. Cada máquina gasta &eestresse&r (força). Se gastar mais do que a fonte gera, tudo para.",
        "",
        "Os &eóculos do engenheiro&r mostram a velocidade e o estresse quando você olha para a máquina.",
    ]),
    ("andesito", "Liga de andesito", "create:andesite_alloy", "A primeira peça", [
        "A &eliga de andesito&r (andesito + ferro ou zinco) é a base das primeiras máquinas: moedor, prensa, misturador, serra, esteira.",
        "",
        "Essa é a &aera mecânica&r: liberada desde o início, em qualquer terra.",
    ]),
    ("nerf", "Moer e lavar não multiplicam", "create:crushed_raw_iron", "Diferente do Create padrão", [
        "No Create padrão, moer minério dá minério extra. &cAqui não dá:&r o moedor devolve a mesma quantidade.",
        "",
        "Lavar minério moído também não dá pepitas extras, e lavar cascalho ou areia não tem receita.",
        "",
        "Para conseguir pepitas sem minerar, use a &ebateia&r (aba &eTerras e recursos&r).",
    ]),
    ("navios", "Navios e física", "minecraft:oak_boat", "Create Aeronautics e Sable", [
        "Com o &eCreate Aeronautics&r dá para montar &enavios&r de verdade: blocos que viram um veículo e navegam com hélice ou vela.",
        "",
        "Hélices e velas estão liberadas desde o começo. Navio é o jeito de levar carga de uma terra para outra.",
        "",
        "Navio pesado demais afunda: ponha &eflutuadores&r (Floater) no casco. Submarino não existe no Caeldun.",
    ]),
]))

C.append(("eras", "Eras e voo", "minecraft:blaze_powder",
          "O que libera o quê, e por que você vai precisar dos vizinhos.", [
    ("mecanica", "Era mecânica", "create:andesite_alloy", "Livre desde o começo", [
        "Rodas d'água, moedores, prensas, esteiras e navios. Tudo isso dá para fazer com o que tem em qualquer terra.",
    ]),
    ("industrial", "Era industrial", "create:brass_ingot", "Travada pela geografia", [
        "As máquinas mais avançadas do Create precisam de &elatão&r (cobre + zinco) e de &equartzo&r.",
        "",
        "&5Zinco&r só existe em Spiderholme.",
        "&bQuartzo&r só existe nas Northlands.",
        "",
        "Ninguém começa com os dois. Para chegar aqui, sua terra vai ter que negociar, se aliar ou conquistar.",
    ]),
    ("artilharia", "Era da artilharia", "create:blaze_burner", "Fogo vem da Burning Isle", [
        "O &eblaze burner&r é a fornalha forte do Create. Ele precisa de um blaze, e &cos blazes só existem na Burning Isle&r.",
        "",
        "Com ele vêm os canhões do &eCreate Big Cannons&r e o resto da metalurgia pesada.",
    ]),
    ("voo", "Voo", "minecraft:phantom_membrane", "Travado até a data combinada", [
        "Balões, envelopes, queimadores e levitita &cnão têm receita por enquanto&r.",
        "",
        "O voo é liberado pelo admin numa data combinada com todo mundo. Até lá, o mundo se conecta por mar.",
        "",
        "Hélices e velas continuam liberadas para navios na água.",
    ]),
]))

C.append(("colonias", "Colônias", "minecolonies:blockhuttownhall",
          "MineColonies: cidadãos que trabalham para você.", [
    ("comeco", "Fundando uma colônia", "minecolonies:supplycampdeployer", "Acampamento ou navio de suprimentos", [
        "Uma colônia começa com um &eacampamento de suprimentos&r (em terra) ou um &enavio de suprimentos&r (na água). Coloque-o onde quer a cidade.",
        "",
        "Dentro dele vem a &eprefeitura&r (town hall). Coloque a prefeitura para fundar a colônia. Ela já começa com &e4 cidadãos&r.",
    ]),
    ("construtor", "O construtor", "minecolonies:blockhutbuilder", "Primeiro prédio de todos", [
        "O &econstrutor&r ergue os outros prédios. Construa a cabana dele primeiro.",
        "",
        "Para cada obra ele pede materiais. Coloque no baú da cabana do construtor o que ele pedir. A prancheta (clipboard) mostra os pedidos da colônia.",
    ]),
    ("trabalhos", "Trabalhos", "minecolonies:blockhutlumberjack", "Cada prédio é uma profissão", [
        "Lenhador, minerador, fazendeiro, pescador, cozinheiro, guarda... cada cabana dá emprego a um cidadão.",
        "",
        "&eAs regras de terra valem para a colônia também&r: o fazendeiro só colhe o que cresce na sua terra, e o minerador só acha o que tem embaixo dela.",
        "",
        "A colônia é protegida: quem não é membro não pode quebrar nem colocar blocos dentro dela.",
    ]),
]))

C.append(("guildas", "Guildas, terras e guerra", "minecraft:white_banner",
          "Partidos, claims, guerra e exército.", [
    ("partido", "Partido (guilda)", "minecraft:white_banner", "Open Parties and Claims", [
        "Junte-se aos amigos num &epartido&r. Quem é do mesmo partido divide as terras protegidas e não se machuca.",
        "",
        "O menu do mod abre com a tecla &e'&r (aspas simples). Também dá para usar &7/openpac-parties&r.",
    ]),
    ("claims", "Proteger terras (claims)", "minecraft:map", "Seus chunks, suas regras", [
        "Você pode &eproteger chunks&r. Nos chunks protegidos ninguém de fora quebra, coloca ou abre nada.",
        "",
        "Faça os claims pelo mapa do menu do mod. Dá para proteger chunks até &e5 chunks de distância&r de onde você está.",
    ]),
    ("guerra", "Guerra", "minecraft:iron_sword", "Só em horário marcado", [
        "Partidos podem declarar guerra e tomar chunks uns dos outros.",
        "",
        "&cGuerra só das 19:00 às 00:30 (horário de Brasília).&r Fora desse horário as terras estão seguras. Uma guerra que já começou pode terminar depois da meia-noite e meia.",
        "",
        "Como funciona:",
        "&7-&r Antes de começar tem &e5 minutos&r de preparação.",
        "&7-&r Uma guerra dura no máximo &e1 hora&r.",
        "&7-&r Disputa-se um setor de até &e4 chunks&r. Ficar no chunk vai capturando. Defensor presente segura a captura.",
        "&7-&r Cada lado tem &e3 vidas&r (aparece no placar da lateral).",
        "&7-&r Depois de uma guerra, quem atacou espera &e2 horas&r para atacar de novo, e quem defendeu fica &e1 hora&r protegido.",
        "",
        "Todo o servidor é avisado quando uma guerra começa.",
    ]),
    ("recrutas", "Exército", "minecraft:emerald", "Villager Recruits", [
        "Você pode &econtratar soldados&r e pagar em &aesmeralda&r:",
        "",
        "&7-&r Recruta: 4",
        "&7-&r Arqueiro: 6",
        "&7-&r Besteiro: 8",
        "&7-&r Escudeiro: 10",
        "&7-&r Nômade: 19",
        "&7-&r Cavaleiro: 20",
        "",
        "Depois de contratados eles não cobram salário. Eles comem, ganham experiência, sobem de nível e obedecem a ordens (seguir, ficar, atacar, patrulhar). Cada jogador pode ter até 100.",
        "",
        "Às vezes aparecem patrulhas de recrutas pelo mapa.",
    ]),
]))

C.append(("economia", "Economia", "lightmanscurrency:coin_gold",
          "Moedas e lojas do Lightman's Currency.", [
    ("moedas", "Moedas", "lightmanscurrency:coin_gold", "Dinheiro de verdade", [
        "O servidor tem moedas: &6cobre, ferro, ouro, esmeralda, diamante e netherite&r, da menor para a maior.",
        "",
        "A &eCasa da Moeda&r (Coin Mint) transforma lingotes em moedas. A moeda de cada metal depende do metal, então cada terra cunha o que tem.",
        "",
        "Guarde as moedas numa &ecarteira&r, que junta e troca o valor automaticamente.",
    ]),
    ("lojas", "Lojas", "lightmanscurrency:display_case", "Venda sem estar online", [
        "Os blocos de &eloja&r (vitrines, prateleiras, máquinas de venda) vendem e compram itens por moedas sozinhos, mesmo com você offline.",
        "",
        "Monte uma loja com o que a sua terra tem de sobra. É o jeito mais simples de comerciar com as outras terras.",
        "",
        "O &eterminal de comércio&r mostra as lojas de todo o servidor que aceitam vendas à distância.",
    ]),
]))

C.append(("itens", "Itens do Caeldun", "caeldun:diamondium_ingot",
          "Itens próprios do servidor e como fazê-los.", [
    ("peixes", "Peixes e carnes", "caeldun:cooked_trout", "Truta, lúcio, cavala e companhia", [
        "Há peixes e carnes próprios do Caeldun: &etruta, lúcio, perca, cavala, bodião, cabrinha, cação, lula, caracol, rã-touro e cavalo&r.",
        "",
        "&ePescando&r: no mar e na praia saem cavala, bodião, cabrinha e cação. Em rio e lago saem truta, perca e lúcio.",
        "",
        "&eCaçando&r: cavalo, burro e mula dão carne de cavalo; lula dá carne de lula; sapo dá rã-touro; golfinho dá banha. O &ecaracol&r sai às vezes ao quebrar grama.",
        "",
        "Todos cru e cozido. Cozinhe na fornalha, no defumador ou na fogueira. Cozido alimenta bem mais.",
        "",
        "&aCaracol&r e &acavalo&r são os mais nutritivos. &cLula&r alimenta pouco.",
    ]),
    ("despensa", "Despensa", "caeldun:hardtack", "Comida de viagem", [
        "&eBiscoito de bordo&r (hardtack): pão assado de novo na fornalha. Alimenta mais que o pão. Bom para levar no navio.",
        "",
        "&eAbóbora-menina&r (marrow): o pedaço come cru e vira semente. Com 8 pepitas de ouro em volta vira a versão dourada.",
    ]),
    ("braeleaf", "Braeleaf", "caeldun:braeleaf", "Folha para curar e enrolar", [
        "&eBraeleaf&r seca na fornalha. Com papel vira um rolo, e o rolo se acende numa fogueira.",
    ]),
    ("diamondium", "Diamondium", "caeldun:diamondium_ingot", "Metal do nível do diamante", [
        "Cada &bdiamante&r minerado dá também &bum lingote de diamondium&r. O diamante só existe nas &fOuter Isles&r. Com &cToque Suave&r o lingote não sai.",
        "",
        "Quem tiver sucata: &b4 sucatas de diamondium&r viram um minério. O minério vai à fornalha (ou alto-forno) e vira lingote.",
        "",
        "Com lingotes dá para fazer &eespada, lança, machado, picareta, pá, enxada, armadura completa e armadura de cavalo&r, todas no nível do diamante. A lança é exclusiva do diamondium.",
        "",
        "9 lingotes viram um bloco.",
    ]),
    ("outros", "E o resto?", "minecraft:knowledge_book", "Pergunte ao EMI", [
        "&eGrama&r: às vezes dá artemísia, abóbora-menina, braeleaf, caracol e flores nativas (algumas só em floresta).",
        "",
        "&eFolhas&r: carvalho e bétula dão avelã; folhas no pântano dão muda de salgueiro. &eCipó&r dá uvas e muda de videira.",
        "",
        "&eAmetista&r: o cristal quebrado às vezes dá &elágrima cristalina&r.",
        "",
        "&eSal&r: balde de água + alga vira balde de água salgada; na fornalha vira sal. Leite + sal vira coalhada.",
        "",
        "&eMingaus&r: garrafa + 3 grãos (trigo, arroz, cevada, aveia, frutas vermelhas). &eVinho&r: garrafa + 3 uvas.",
        "",
        "Pesquise &7caeldun&r no EMI para ver todos e o que dá para fazer com cada um.",
    ]),
]))


# ---------------------------------------------------------------- montagem
def icon(i):
    return {"id": i, "count": 1}


def chapter_layout(n):
    """Zigue-zague em duas colunas: legível, sem linhas cruzando."""
    return [(0.0 if k % 2 == 0 else 2.0, float(k) * 1.5) for k in range(n)]


def build():
    lang = {}
    used_icons = set()
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "chapters").mkdir(parents=True)
    (OUT / "lang").mkdir()

    (OUT / "data.snbt").write_text(snbt({
        "default_autoclaim_rewards": "disabled",
        "default_consume_items": False,
        "default_quest_shape": "circle",
        "default_reward_team": False,
        "disable_gui": False,
        "drop_book_on_death": False,
        "fallback_locale": LOCALE,
        "lock_message": "",
        "pause_game": False,
        "progression_mode": "flexible",
        "show_lock_icons": False,
        "version": 13,
    }) + "\n")
    (OUT / "chapter_groups.snbt").write_text(snbt({"chapter_groups": []}) + "\n")

    for ci, (fname, title, ic, sub, quests) in enumerate(C):
        cid = hid("chapter", fname)
        used_icons.add(ic)
        lang[f"chapter.{cid}.title"] = title
        lang[f"chapter.{cid}.chapter_subtitle"] = [sub]
        qlist, prev = [], None
        for (key, qt, qic, qsub, desc), (x, y) in zip(quests, chapter_layout(len(quests))):
            qid = hid("quest", fname, key)
            used_icons.add(qic)
            q = {"id": qid, "x": x, "y": y, "icon": icon(qic), "shape": "rsquare" if prev is None else "circle",
                 "size": 1.5 if prev is None else 1.0,
                 "tasks": [{"id": hid("task", fname, key), "type": "ftbquests:checkmark"}]}
            if prev:
                q["dependencies"] = [prev]
            qlist.append(q)
            prev = qid
            lang[f"quest.{qid}.title"] = qt
            lang[f"quest.{qid}.quest_subtitle"] = qsub
            lang[f"quest.{qid}.quest_desc"] = desc
        (OUT / "chapters" / f"{fname}.snbt").write_text(snbt({
            "default_hide_dependency_lines": False,
            "default_quest_shape": "",
            "filename": fname,
            "group": "",
            "icon": icon(ic),
            "id": cid,
            "order_index": ci,
            "quest_links": [],
            "quests": qlist,
            "images": [],
        }) + "\n")

    (OUT / "lang" / f"{LOCALE}.snbt").write_text(snbt(dict(sorted(lang.items()))) + "\n")
    nq = sum(len(c[4]) for c in C)
    print(f"ok: {len(C)} capítulos, {nq} quests em {OUT.relative_to(ROOT)}")
    return used_icons


def check_icons(icons, mods_dir):
    """Confere se cada ícone existe: vanilla, jars do pack ou itens do KubeJS."""
    known = set()
    for jar in Path(mods_dir).glob("*.jar"):
        with zipfile.ZipFile(jar) as z:
            for n in z.namelist():
                p = n.split("/")
                if len(p) == 5 and p[0] == "assets" and p[2] == "models" and p[3] == "item" and n.endswith(".json"):
                    known.add(f"{p[1]}:{p[4][:-5]}")
    kjs = (ROOT / "pack/overrides/kubejs/startup_scripts/itens_settlers.js").read_text()
    falta = []
    for i in sorted(icons):
        ns, name = i.split(":")
        if ns == "minecraft":
            continue  # conferidos no jogo
        if ns == "caeldun":
            if name not in kjs and not any(name.endswith(s) and name.startswith(p) for p, s in
                                           [("raw_", ""), ("cooked_", ""), ("diamondium_", "")]):
                falta.append(i)
            continue
        if i not in known:
            falta.append(i)
    if falta:
        sys.exit("ícones que não existem: " + ", ".join(falta))
    print(f"ícones conferidos em {mods_dir}")


if __name__ == "__main__":
    icons = build()
    if len(sys.argv) > 1:
        check_icons(icons, sys.argv[1])
