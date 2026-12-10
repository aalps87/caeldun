# Prompt para o GPT/Codex — mapa do Caeldun

> Cole tudo abaixo da linha no Codex, com o repositório `caeldun/` aberto.

---

Você vai construir o mapa de um servidor Minecraft chamado **Caeldun**. É um arquipélago no estilo do servidor Settlers III, rodando em **NeoForge 1.21.1** com Create. Sua parte é **só o mapa**: relevo, biomas, água, cavernas e exportação do mundo. Outra pessoa (o Claude) cuida de mods, minérios, mobs, receitas e regras. Por isso, **não** coloque minérios nem estruturas vanilla, e não mexa nas pastas `pack/`, `kubejs/` ou `config/`.

Trabalhe dentro de `worldgen/`. Tudo tem que ser **reproduzível por script**: alguém roda um comando e o mundo sai igual. Use Python (numpy + Pillow) para gerar as imagens e **WorldPainter por linha de comando** (`wpscript`, a API de scripts em JavaScript do WorldPainter) para montar e exportar o mundo. Antes de escrever o script, confira a API do `wpscript` na documentação oficial do WorldPainter (worldpainter.net, seção Scripting) e não invente funções. Se algo não der por script, documente o passo manual exato no README.

## 1. Números fixos

| Item | Valor |
|---|---|
| Tamanho | **8.192 (X) × 11.264 (Z)** blocos, o comprido é norte–sul |
| Coordenadas | X de −4.096 a 4.096; Z de −5.632 a 5.632 (centro em 0,0). Norte = Z negativo |
| Versão de exportação | Minecraft 1.21 (formato 1.18+), altura de −64 a 319 |
| Nível do mar | Y 62 |
| Pico mais alto | perto de Y 306, nas Northlands |
| Plataforma rasa | da costa até algumas centenas de blocos (200–400) mar adentro, com fundo de 2 a 15 blocos de água |
| Abismo | depois da plataforma, fundo com **mais de 40 blocos de água** (fundo abaixo de Y 22, ideal Y −10 a 10) |
| Spawn | em **Tirwenn** (região 10), em terreno plano perto da costa |
| Fora do mapa | tudo abismo |

## 2. As 5 terras e 15 regiões

Cada região é **um bioma próprio**. Os IDs abaixo já são registrados pelo pack (o Claude cria os JSONs com esses nomes exatos). Na máscara de regiões, use **exatamente** estas cores (RGB), sem antialiasing.

| # | Região | Terra | Bioma | Cor da máscara | Relevo e cobertura |
|---|---|---|---|---|---|
| 1 | Fearnmuir | Outer Isles | `caeldun:fearnmuir` | 200,200,255 | Ilha fria e ventosa, quase sem árvores. Urze (podzol, arbustos baixos), campos de grama na costa (machair), praias de areia branca e falésias |
| 2 | Dunbarra | Outer Isles | `caeldun:dunbarra` | 160,160,230 | Igual à 1, mais rochosa, com colinas baixas até ~Y 140 |
| 15 | Burning Isle | Outer Isles | `caeldun:burning_isle` | 120,20,20 | Ilha isolada no mar aberto. **Falésias de ~60 blocos** em volta toda. Interior de cinzas (coarse dirt, gravel), blackstone, basalto e magma, com rachaduras de lava. Sem água doce |
| 3 | Ardveil | Northlands | `caeldun:ardveil` | 30,90,40 | Floresta densa de pinheiro (spruce) com carvalho. Montanhas altas e alagados ("bog") nos vales |
| 4 | Dùnross | Northlands | `caeldun:dunross` | 50,110,60 | Pinhais densos e montanhas. É aqui que fica o pico de ~Y 306 |
| 5 | Sgorrachan | Northlands | `caeldun:sgorrachan` | 90,120,100 | Montanhas mais peladas e rochosas, lagos de altitude |
| 14 | Ardcarran | Northlands | `caeldun:ardcarran` | 70,140,140 | Ilha ou península no **nordeste** das Northlands, com pinhal e costa recortada |
| 6 | Ruannis | Spiderholme Isles | `caeldun:ruannis` | 100,60,120 | Ilhas florestais frias à beira do abismo: amieiro (dark oak), carvalho, muita samambaia |
| 7 | Maigor | Spiderholme Isles | `caeldun:maigor` | 130,80,150 | Igual, mata mais fechada |
| 8 | Cannoch | Spiderholme Isles | `caeldun:cannoch` | 160,100,180 | Igual, mais aberta, com canais rasos entre ilhas |
| 9 | Colvane | Breadbasket | `caeldun:colvane` | 230,200,60 | A terra mais quente, plana e fértil. Prados, poucas palmeiras (jungle) na costa, enseadas |
| 10 | Tirwenn | Breadbasket | `caeldun:tirwenn` | 250,230,120 | Igual, com o **spawn** |
| 11 | Morvethan | Rainlands | `caeldun:morvethan` | 60,150,60 | Clima ameno e chuvoso. Carvalhal antigo (oak e birch grandes), colinas |
| 12 | Ionfarr | Rainlands | `caeldun:ionfarr` | 80,170,80 | Colinas e **montanhas** de até ~Y 220. O ferro fica embaixo das montanhas, então ponha relevo alto aqui |
| 13 | Ardnamor | Rainlands | `caeldun:ardnamor` | 100,190,100 | Carvalhal, vales com rios |
| — | Mar raso | — | `caeldun:mar_raso` | 40,120,200 | A plataforma em volta das terras |
| — | Abismo | — | `caeldun:abismo` | 10,30,80 | O mar fundo entre as terras |
| — | Rio e lago | — | `caeldun:rio` | 80,170,230 | Água doce **acima** do nível do mar e rios |

## 3. Layout sugerido

Pode ajustar as formas, mas mantenha estas regras:

- **Northlands** ocupam o norte (mais ou menos Z −5.600 a −1.800), a maior terra e a mais alta. Ardcarran fica no nordeste, separada por um canal raso.
- **Rainlands** ficam no centro e no leste (Z −1.800 a 1.800).
- **Breadbasket** fica no sul (Z 2.200 a 5.400). Terra baixa, com o ponto mais alto em ~Y 110.
- **Spiderholme Isles**: grupo de 3 a 6 ilhas a oeste do centro, **à beira do abismo**, com canais rasos entre elas.
- **Outer Isles** (Fearnmuir e Dunbarra): cordão de ilhas no extremo oeste e noroeste.
- **Burning Isle**: sozinha no sudoeste, a pelo menos ~800 blocos de qualquer outra terra, cercada de abismo.
- **Entre terras diferentes sempre tem abismo**, assim a travessia exige navio. Dentro da mesma terra, regiões vizinhas se ligam por terra ou por plataforma rasa.
- Uns **35–45% do mapa é terra**. O resto é mar raso e abismo.
- A linha de neve fica em ~Y 285 no sul e desce uns 3 blocos por km para o norte (~Y 205 nos pinhais do norte). Use a camada de neve/gelo do WorldPainter por altitude, só nos picos.

## 4. Relevo

- Gere o heightmap em Python, com ruído em várias escalas (fBm/ridged) moldado por máscaras de terra desenhadas à mão no script (polígonos ou blobs). Dá pra fazer costa recortada com ruído de domínio, falésias com degraus, vales de rio e montanhas com cristas.
- Saídas:
  - `worldgen/out/heightmap_16bit.png` (8192×11264, 16 bits)
  - `worldgen/out/regioes.png` (cores da tabela, 8 bits, sem antialias)
  - `worldgen/out/agua_doce.png` (rios e lagos)
- **Rios:** saem das montanhas e descem até o mar. Lagos ficam acima de Y 62. Água acima do nível do mar é sempre doce, e isso importa para a gameplay.
- **Cavernas:** use a camada de cavernas e cavernões do WorldPainter com intensidade moderada nas Northlands e Rainlands, baixa no resto. Nada de cavernas abertas no fundo do abismo.
- **Árvores e vegetação:** use as camadas de floresta e plantas do WorldPainter por região, conforme a tabela.

## 5. Minérios e população (importante)

- **Desligue a camada Resources do WorldPainter** em todo o mapa. Os minérios são gerados pelo pack, por bioma.
- Para o jogo gerar esses minérios, teste no piloto (passo 6) se exportar com a camada **Populate** do WorldPainter faz o Minecraft rodar as features do bioma (minérios) nos chunks exportados.
  - **Antes de abrir o mundo pela primeira vez**, rode `python3 tools/fix_leveldat.py worldgen/out/world/level.dat`. O Minecraft só roda features de biomas que estão na fonte de biomas do `level.dat`, e o WorldPainter grava a fonte vanilla. O script troca pela lista dos 18 biomas `caeldun:*` (já testado no servidor). Sem isso o Populate não põe minério nenhum, e o teste dá falso negativo.
  - **Se funcionar:** use Populate no mapa todo e desligue árvores e estruturas vanilla, para não duplicar com as do WorldPainter.
  - **Se não funcionar:** avise no README. Nesse caso, crie no WorldPainter uma camada Resources personalizada por terra, seguindo a tabela de minérios em `docs/minerios.md` (o Claude escreve esse arquivo), e pinte cada uma pela máscara.
- Sem vilas, templos, mineshafts ou portais em ruínas.

## 6. Biomas personalizados no WorldPainter

- O WorldPainter permite **biomas personalizados**. Cadastre os 18 IDs da tabela e pinte-os a partir de `regioes.png`.
- **Se o WorldPainter não conseguir gravar IDs com namespace (`caeldun:...`)** na exportação 1.18+, pinte com biomas vanilla de marcador, um por região, todos diferentes, e grave o mapeamento em `worldgen/out/biomas_marcador.json` (`{"minecraft:meadow": "caeldun:tirwenn", ...}`). O Claude troca os biomas depois, com script.

## 7. Ordem de trabalho

1. **Piloto de 512 × 512** com um pedaço de cada tipo (costa, plataforma, abismo, falésia, montanha, rio) e 3 biomas personalizados. Exporte e confira:
   - (a) se o mundo abre no NeoForge 1.21.1 com o pack (`build/server`, o Claude te diz quando estiver pronto);
   - (b) se `F3` mostra `caeldun:...` como bioma;
   - (c) se o teste do Populate funciona.

   Escreva o resultado em `worldgen/PILOTO.md` **antes** de seguir.
2. Mapa inteiro em escala reduzida (1 pixel = 8 blocos), para aprovação do formato das terras: `worldgen/out/preview.png` colorido por região, com o abismo escuro.
3. Mapa inteiro em escala real, exportado para `worldgen/out/world/` (pasta de mundo pronta, com `level.dat`).
4. Um comando `worldgen/build.sh` que refaz tudo do zero.

## 8. Critérios de aceite

- O mundo abre no servidor do pack sem erro e sem "chunks regenerados".
- Em qualquer ponto, o bioma no `F3` bate com a cor de `regioes.png` naquela coordenada. Escreva um script `worldgen/check_biomes.py` que sorteie 200 pontos e compare.
- O abismo começa a 200–400 blocos da costa e tem fundo com mais de 40 blocos de água.
- Entre terras diferentes não dá pra passar a pé nem nadando só por água rasa.
- O spawn fica em Tirwenn.
- O mundo exportado ocupa no máximo uns 6 GB (se passar, avise).
- Nenhum minério vanilla e nenhuma estrutura no mundo exportado.

## 9. O que entregar

```
worldgen/
  build.sh               # refaz tudo
  gen_heightmap.py       # relevo, máscaras
  wp_build.js            # script wpscript: importa, pinta, exporta
  check_biomes.py
  PILOTO.md
  README.md              # como rodar, versões usadas, passos manuais se houver
  out/ (heightmap_16bit.png, regioes.png, agua_doce.png, preview.png, biomas_marcador.json se precisar, world/)
```

Não comite `out/world/` no git: é grande. Comite só os scripts e as imagens. Se tiver dúvida de design (formato de uma terra, onde fica uma região), escolha algo razoável, anote em `worldgen/README.md` e siga.
