# Minérios por terra

Gerados pelo datapack `pack/datapack/caeldun`, que é produzido por `tools/gen_worldgen.py`. Os minérios vanilla não existem nos biomas do Caeldun. O zinco do Create está desligado no mundo todo e só volta em Spiderholme.

Este arquivo também serve de referência para o mapa: se o Populate do WorldPainter não funcionar, as camadas Resources personalizadas por terra seguem esta tabela.

| Terra | Biomas | Minério | Faixa Y | Forma | Por chunk |
|---|---|---|---|---|---|
| Todas | todos | carvão, cobre, ferro (traço) | −60..300 | uniforme | 4 / 3 / 3 veios pequenos |
| **Rainlands** | morvethan, ionfarr, ardnamor | ferro | −24..200 | trapézio, centro Y 88 | 24 |
| | | ferro (montanha) | 80..319 | trapézio, pico Y 232 | 90 (só existe onde tem terreno alto) |
| | | ferro (fundo) | −64..96 | trapézio, pico Y 16 | 10 + 10 pequenos |
| **Northlands** | ardveil, dunross, sgorrachan, ardcarran | carvão baixo | 0..192 | trapézio, centro Y 96 | 20 |
| | | carvão alto | 136..319 | uniforme | 30 |
| | | ferro | −24..112 | trapézio, centro Y 44 | 8 |
| | | quartzo (em pedra) | −48..128 | trapézio, pico Y 40 | 12 |
| | | ametista | geodos | vanilla | — |
| **Ardcarran** (além do de cima) | ardcarran | lápis | −64..64 | uniforme | 8 |
| | | esmeralda | −16..200 | trapézio, centro Y 92 | 30 |
| **Breadbasket** | colvane, tirwenn | cobre (veio grande) | −16..112 | trapézio, pico Y 48 | 16 + 10 pequenos |
| | | pedregulhos de cobre | superfície | 1 a cada 12 chunks | — |
| | | esmeralda | −16..200 | trapézio, centro Y 92 | 30 |
| **Outer Isles** | fearnmuir, dunbarra, burning_isle | ouro | −64..32 | trapézio, centro −16 | 8 |
| | | ouro extra | −64..−48 | uniforme | 3 |
| | | diamante | −64..16 | trapézio, centro −24 | 9 pequenos + 4 enterrados + 1 grande a cada 6 chunks |
| | | redstone | −64..15 | uniforme | 6 |
| | | redstone fundo | −96..−32 | trapézio | 10 |
| **Spiderholme** | ruannis, maigor, cannoch | lápis | −32..32 | trapézio, centro Y 0 | 6 + 6 enterrados |
| | | zinco (Create) | −63..70 | trapézio | 10 |
| **Burning Isle** (além das Outer Isles) | burning_isle | magma, blackstone | −64..160 | manchas | — |
| Mar e rio | mar_raso, abismo, rio | só traço | | | |

## Não feito (sem mod pronto)

- **Enxofre e cinábrio** nas paredes de caverna das Northlands: nenhum mod NeoForge 1.21.1 do pack adiciona esses blocos. Ficam de fora.

## Outras regras de mundo do datapack

- Ovelhas só nascem nas Outer Isles (fearnmuir, dunbarra) e nas montanhas (sgorrachan, ionfarr).
- Blazes só na Burning Isle, que não tem chuva e tem cinza no ar.
- Sem dungeons (monster rooms) e sem árvores do bioma: as árvores vêm do WorldPainter.
