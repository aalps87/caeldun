# Caeldun: servidor estilo Settlers com Create (só mods)

Modpack NeoForge 1.21.1 (Modrinth), servidor e regras do mundo. O mapa é feito à parte no WorldPainter: veja `docs/PROMPT-MAPA-GPT.md`.

## Estrutura

| Caminho | O que é |
|---|---|
| `pack/mods.txt` | Lista de mods (slugs do Modrinth). `pack/lock.json` = versões travadas |
| `pack/curseforge.json` | Mods que só existem no CurseForge (MineColonies e dependências, FTB Quests). `pack/cf_lock.json` = versões travadas. Vão no `.mrpack` dentro de `overrides/mods` |
| `pack/overrides/` | Vai para o cliente e o servidor: configs dos mods e scripts KubeJS |
| `pack/datapack/caeldun/` | Gerado: 18 biomas, minérios por terra, tags, regras. **Não edite à mão** |
| `tools/gen_worldgen.py` | Gera biomas e minérios do datapack |
| `tools/gen_loot.py` | Gera tabelas e modificadores de loot (pesca, bichos, grama, folhas, cipó, ametista, diamante) que dão os itens do Caeldun. Escreve em `kubejs/data/`, não no datapack |
| `tools/gen_rules.py` | Gera regras: sem mending e looting, sem olho do ender, nerf de duplicação do Create |
| `tools/build.py` | Resolve mods, baixa, monta o `.mrpack` e o servidor |
| `tools/texturas.py` | Gera as texturas dos itens do Settlers sem equivalente nos mods (recolor das vanilla) em `kubejs/assets/caeldun`. Itens em `kubejs/startup_scripts/itens_settlers.js`, receitas em `server_scripts/receitas_settlers.js` |
| `tools/deploy_host.py` | Sobe mods, configs e datapack para o servidor na host pela API do painel (roda no GitHub Actions) |
| `tools/fix_leveldat.py` | Põe os biomas caeldun na fonte de biomas do `level.dat` do mapa |
| `tools/converte_mapa.py` | Troca os biomas marcadores pelos caeldun (`docs/biomas_marcador.json`), volta os chunks para `carvers` para o jogo gerar os minérios e roda o `fix_leveldat` |
| `docs/minerios.md` | Tabela de minérios por terra |

## Montar tudo

```bash
python3 tools/gen_worldgen.py <pasta data do jar vanilla>   # datapack: biomas e minérios
python3 tools/gen_loot.py                                    # loot dos itens do Caeldun
python3 tools/gen_rules.py <jar do create>                  # datapack: regras
python3 tools/build.py --download --mrpack --deploy
```

- `build/caeldun-<versão>.mrpack`: o pack dos jogadores. Importe no Prism, Modrinth App ou ATLauncher.
- `build/server/`: o servidor pronto. Rode `./run.sh --nogui`. A RAM fica em `user_jvm_args.txt` (4 GB).

## Colocar o mapa

1. Desligue o servidor.
2. Copie a pasta do mundo exportado para `build/server/world`. Use uma cópia, porque o passo 3 altera os arquivos.
3. Rode `python3 tools/converte_mapa.py build/server/world docs/biomas_marcador.json --status carvers`. Na primeira carga de cada chunk, o jogo gera os minérios do pack, a grama e as flores; o relevo, as cavernas e as árvores do mapa não mudam. Testado no piloto (dez/2026).
4. Rode `python3 tools/build.py --deploy`. Isso recopia o datapack para `world/datapacks/caeldun`.
5. Ligue o servidor e confira com `/locate biome caeldun:colvane` e com o F3 no jogo.

## Atualização automática (GitHub + packwiz)

A cada push na `main`, o workflow `.github/workflows/pack.yml` roda `tools/packwiz.py` e publica o pack na branch `pack`. Lá ficam os mods (só os links, sem os jars), as configs e os scripts. O jogo de cada um confere essa branch antes de abrir e baixa só o que mudou. Mod que sai da lista é apagado da pasta.

URL do pack: `https://raw.githubusercontent.com/<dono>/<repo>/pack/pack.toml`

| Launcher | Como configurar (uma vez só) |
|---|---|
| **Prism** (recomendado) | Baixe o `Caeldun-Prism.zip` da branch `pack` e arraste para a janela do Prism. A instância já traz o comando que atualiza tudo sempre que você clica em Jogar |
| **TLauncher** | Baixe o `Caeldun-TLauncher.bat` da branch `pack` e rode antes de jogar (pode ficar na área de trabalho). Na primeira vez ele baixa o Java 21, instala o NeoForge e guarda mods de outros modpacks em `mods-antigos`. No TLauncher: entre com a conta Microsoft, escolha `neoforge-21.1.268` e ponha 6 GB de RAM nas configurações |
| **CurseForge** | Crie um perfil NeoForge 1.21.1 (21.1.268). Em *Open Folder*, coloque o `atualizar.bat` da branch `pack` e rode antes de jogar. Precisa do Java 21 instalado |
| **Outros** | Mesma ideia: `atualizar.bat` (Windows) ou `atualizar.sh` (Linux/Mac) na pasta do jogo da instância |

Mudou algo no pack? Suba o `pack/version.txt`, faça commit e push. Em cerca de 1 minuto todo mundo recebe.

### Servidor na host (deploy automático)

O workflow `.github/workflows/deploy.yml` roda `tools/deploy_host.py` a cada push na `main` que mexa em `pack/`. Pela API do painel (Pterodactyl, BlazeHosting) ele:

1. compara os jars de `mods/` da host com `lock.json` + `cf_lock.json` e as configs/datapack com o último deploy (`/.caeldun-deploy` na host);
2. se nada mudou, para aí;
3. se mudou: avisa no chat, espera 60 s, desliga, apaga os jars que saíram, envia os novos, envia `pack/overrides` e recria `world/datapacks/caeldun`, e liga de novo.

Configuração (uma vez): no painel, em *Configurações da conta → Credenciais de API*, gere uma chave (sem restrição de IP, porque o GitHub muda de IP). No GitHub, em *Settings → Secrets and variables → Actions*, crie o secret `PTERO_KEY` com ela. Para subir sem reiniciar, rode o workflow `deploy` à mão em *Actions* e desmarque *reiniciar*. Teste local: `PTERO_KEY=... python3 tools/deploy_host.py --dry-run` mostra o que mudaria sem alterar nada.

## Regras do jogo e onde ficam

| Regra | Onde |
|---|---|
| Minérios por terra (no mundo seed 17: o jogo gera os minérios normais e o script troca por terra na primeira carga do chunk). Os modificadores de bioma que tiram minérios ficam em `docs/so_mapa_worldpainter/` e **não** podem ir para o mundo seed 17 | `kubejs/startup_scripts/terras_minerios.js` |
| Nome da terra na tela ao entrar nela; com bússola ou mapa na mão, aparece na barra de ação | `kubejs/startup_scripts/terras_aviso.js` |
| Blazes só na Burning Isle; ovelhas só em Fearnmuir e Dunbarra | spawns dos biomas, `gen_worldgen.py` |
| Plantação por terra: trigo no Breadbasket (Rainlands 1%), abóbora em Spiderholme, batata e beterraba em tudo (Outer 20%), céu aberto, 70% por passo | `kubejs/startup_scripts/plantacoes.js` |
| Submarino (Create Deep Seas: lastro, propulsor submarino, oxigênio, pressão, escafandro) sem receita, para sempre. Barcos, velas, âncora e flutuadores liberados | `kubejs/server_scripts/eras.js`, `ITENS_DE_SUBMARINO` |
| Voo (balões, queimador, levitita) travado até a data combinada | `kubejs/config/caeldun.json`: `voo_liberado: true` e depois `/reload` |
| Estações: 1 estação = 2 dias reais (servidor 24 h) | `config/sereneseasons/seasons.toml`, `sub_season_duration = 48` |
| Só sede, sem temperatura; beber com a mão | `config/toughasnails/` |
| Guerra só das 19:00 às 00:30 (horário de Brasília) | `config/opac_warfare-war.toml`, `blocked_windows` |
| Exército (Villager Recruits) sem territórios próprios: claims e guerra ficam com o OPAC. Limpeza de flechas desligada (batia no Sable e enchia o log) | `config/recruits-server.toml`: `AllowClaiming`, `AllowArrowCleaning` |
| Dentro da mochila (Sophisticated Backpacks) o peso cai pela metade; mochila na mochila, metade de novo. Mod nosso: código em `mods-proprios/caeldun-mochila/`, compile com `build.sh`, depois atualize `sha512`, `sha1` e `size` da entrada `caeldun-mochila` no `lock.json` | `mods-proprios/caeldun-mochila/src/caeldun/mochila/Peso.java` |
| Peso (Encumbered), comida estraga (Spoiled), corpo no chão (Corpse) | configs padrão em `pack/overrides/config/` |

Depois de mudar uma config: suba o `version.txt` e dê push. O servidor e os jogadores recebem sozinhos.

## Pendências conhecidas

- **Streams Reflowing desligado para chunks novos** (só na host, `config/streamsreflowing.properties`: `generateStreams=false`, `generateLakes=false`). O mapa já está pré-gerado, então os rios dele não mudam. Os únicos chunks novos são os do Sable, que guarda navios e contraptions a ~20.480.000 blocos. O Streams Reflowing travava a thread principal planejando rios lá (dez/2026: uma árvore do Tree Physics, já removido, saiu voando e o servidor parou de responder). Não ligue de volta.
- **Barcos com física (dez/2026):** o script de minérios marcava com uma barreira todo chunk do Overworld, inclusive os plots do Sable (~20 milhões de blocos). Quando um barco se dividia (ex.: quebrar a vela), o Sable tentava mover a barreira para baixo do mundo e o barco sumia. Desde a 0.2.12 o script ignora chunks além de 10 milhões de blocos e remove as barreiras antigas dos plots quando carregam.
- **Lag (dez/2026, spark):** com 4 jogadores o tick ficava em ~40 ms de mediana e caía para 10 TPS; 44% era atualização de mobs. Na host: `simulation-distance=6` (era 8) e `view-distance=10` (era 12). O script de minérios usa no máximo 4 ms por tick e pausa quando o servidor está atrasado. A inicialização usa `-Xms128M -Xmx15115M` sem flags de GC: para mudar, é preciso pedir à BlazeHosting em *Inicialização → Solicitar alteração*.
- `max-tick-time=-1` no `server.properties`: com isso, quando o servidor trava, não sai crash report com o estado das threads. Para investigar um travamento, ponha `60000` temporariamente.


- O enxofre e o cinábrio da doc não existem em nenhum mod do pack.
- O In Control loga `Error writing areas.json` no boot. Não usamos áreas dele, então é inofensivo.
- O erro do template `avaritia` do CloudWorks no log é inofensivo.
