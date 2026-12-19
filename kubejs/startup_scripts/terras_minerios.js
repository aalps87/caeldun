// Minérios por terra (só no Overworld). Terra = ilha mais próxima do centro do chunk.
// O mundo foi gerado com os minérios normais. Na primeira vez que cada chunk carrega, este
// script troca os minérios que não pertencem àquela terra. O chunk processado ganha uma
// barreira na camada mais baixa (canto 0,0 do chunk, dentro da bedrock) e nunca é refeito.
//
//  - Minério da terra: fica.
//  - Carvão, cobre e ferro fora da terra deles: ficam em ~25% dos chunks (traços).
//  - Outro minério: em CONVERTE% dos chunks vira o minério típico da terra, senão vira pedra
//    (ou deepslate). A decisão é por chunk e por tipo, para os veios ficarem inteiros.
//  - Pedras listradas do Create (crimsite, asurine, ochrum, veridium) só ficam na terra delas.
//  - Só roda de madrugada (ORE_HORA_INI até ORE_HORA_FIM, horário de Brasília) e com o servidor
//    vazio. Com qualquer jogador online fica parado. Nesse horário varre o mapa inteiro, chunk por
//    chunk (as regiões de ORE_REGIOES), com até ORE_ORCAMENTO_MS por tick. A thread principal nunca
//    espera: a leitura do disco e o carregamento vão em segundo plano (até ORE_PARALELO chunks) e o
//    script só confere a cada tick se ficaram prontos. Em 19/12/2026 a versão que esperava a
//    leitura (.join()) travou o servidor por 20 h. O ponto onde parou fica em
//    kubejs/config/minerios_varredura.json, e a próxima madrugada continua dali. Quando chega ao fim,
//    para de vez. Enquanto a varredura não termina, quem jogar num chunk ainda não visitado vê os
//    minérios originais.
//  - Chunks longe do mapa (|x| ou |z| acima de ORE_LIMITE_CHUNK) são ignorados. Lá ficam os
//    "plots" do Sable (barcos e árvores com física, a ~20 milhões de blocos). A barreira de
//    marcação dentro de um barco quebrava o barco quando ele se dividia (dez/2026: um barco
//    sumiu ao quebrarem a vela). Barreiras antigas nesses chunks são removidas ao carregar.

const OreChunkLoad = Java.loadClass('net.neoforged.neoforge.event.level.ChunkEvent$Load')
const OreServerTick = Java.loadClass('net.neoforged.neoforge.event.tick.ServerTickEvent$Post')
const OreRegistries = Java.loadClass('net.minecraft.core.registries.BuiltInRegistries')
const OreRL = Java.loadClass('net.minecraft.resources.ResourceLocation')
const OreBlockPos = Java.loadClass('net.minecraft.core.BlockPos')
const OreIdMap = Java.loadClass('java.util.IdentityHashMap')
const OreChunkPos = Java.loadClass('net.minecraft.world.level.ChunkPos')
const OreTicket = Java.loadClass('net.minecraft.server.level.TicketType')

const ORE_ILHAS = [
  [623, -1876, 'spider'], [-4197, 2535, 'outer'], [1598, 3470, 'bread'],
  [6590, 5354, 'north'], [-4606, 9337, 'rain'],
]
function oreTerraDe(x, z) {
  let melhor = null, dmin = Infinity
  for (let i = 0; i < ORE_ILHAS.length; i++) {
    let dx = x - ORE_ILHAS[i][0], dz = z - ORE_ILHAS[i][1]
    let d = dx * dx + dz * dz
    if (d < dmin) { dmin = d; melhor = ORE_ILHAS[i][2] }
  }
  return melhor
}

// tipo: [minério normal, minério deepslate]
const ORE_TIPOS = {
  coal: ['minecraft:coal_ore', 'minecraft:deepslate_coal_ore'],
  iron: ['minecraft:iron_ore', 'minecraft:deepslate_iron_ore'],
  copper: ['minecraft:copper_ore', 'minecraft:deepslate_copper_ore'],
  gold: ['minecraft:gold_ore', 'minecraft:deepslate_gold_ore'],
  redstone: ['minecraft:redstone_ore', 'minecraft:deepslate_redstone_ore'],
  lapis: ['minecraft:lapis_ore', 'minecraft:deepslate_lapis_ore'],
  diamond: ['minecraft:diamond_ore', 'minecraft:deepslate_diamond_ore'],
  emerald: ['minecraft:emerald_ore', 'minecraft:deepslate_emerald_ore'],
  zinc: ['create:zinc_ore', 'create:deepslate_zinc_ore'],
  quartz: ['minecraft:nether_quartz_ore', 'minecraft:nether_quartz_ore'],
}
// blocos crus dos veios grandes: [tipo, bloco que fica no lugar]
const ORE_CRUS = {
  'minecraft:raw_iron_block': ['iron', 'minecraft:tuff'],
  'minecraft:raw_copper_block': ['copper', 'minecraft:granite'],
}
// pedra listrada do Create: terras onde fica
const ORE_LISTRADAS = {
  'create:crimsite': { rain: true, north: true },
  'create:asurine': { spider: true },
  'create:ochrum': { outer: true },
  'create:veridium': { bread: true },
}

const ORE_FICA = {
  rain: { iron: true },
  north: { coal: true, iron: true, quartz: true },
  bread: { copper: true, emerald: true },
  outer: { gold: true, diamond: true, redstone: true },
  spider: { lapis: true, zinc: true },
}
const ORE_TRACOS = { coal: 0.25, copper: 0.25, iron: 0.25 }
// minério típico quando converte: [lista p/ camada de pedra, lista p/ camada de deepslate]
const ORE_TIPICO = {
  rain: [['iron'], ['iron']],
  north: [['coal'], ['quartz']],
  bread: [['copper'], ['copper']],
  outer: [['gold', 'redstone'], ['gold', 'redstone']],
  spider: [['lapis', 'zinc'], ['lapis', 'zinc']],
}
const ORE_CONVERTE = 0.35

const ORE_ORCAMENTO_MS = 35 // por tick, só de madrugada e sem ninguém (o tick tem 50 ms)
const ORE_PARALELO = 16    // chunks lendo/carregando ao mesmo tempo
const ORE_TIMEOUT_MS = 120000 // chunk que não carrega nesse tempo é largado (volta na próxima varredura)
const ORE_HORA_INI = 1      // 01:00 de Brasília (a guerra acaba 00:30)
const ORE_HORA_FIM = 7      // até 06:59
const ORE_LIMITE_CHUNK = 625000 // 10 milhões de blocos: muito além do mapa, antes dos plots do Sable
// regiões .mca do mapa (world/region em dez/2026: retângulo exato x -14..17, z -8..22)
const ORE_REGIOES = { x0: -14, x1: 17, z0: -8, z1: 22 }
const ORE_PROGRESSO = 'kubejs/config/minerios_varredura.json'

const oreEstado = { pronto: false, mapa: null, stone: null, deepslate: null, barreira: null,
  tipoEstado: {}, pred: null, feitos: 0, pulados: 0, mudados: 0, ms: 0, ultimoLog: 0, sujo: false }
const oreInfos = [] // mapa guarda o índice aqui (objetos JS dentro de mapa Java viram outra coisa)

function oreBloco(id) {
  return OreRegistries.BLOCK.get(OreRL.parse(id))
}

function orePreparar() {
  let mapa = new OreIdMap()
  let poe = (id, info) => {
    let b = oreBloco(id)
    if (b == null || String(OreRegistries.BLOCK.getKey(b)) != id) {
      console.warn('[minerios] bloco não encontrado: ' + id)
      return
    }
    let estados = b.getStateDefinition().getPossibleStates()
    oreInfos.push(info)
    let idx = oreInfos.length - 1
    for (let i = 0; i < estados.size(); i++) mapa.put(estados.get(i), idx)
  }
  for (let tipo in ORE_TIPOS) {
    if (tipo == 'quartz') continue
    poe(ORE_TIPOS[tipo][0], { tipo: tipo, fundo: false })
    poe(ORE_TIPOS[tipo][1], { tipo: tipo, fundo: true })
    oreEstado.tipoEstado[tipo] = [oreBloco(ORE_TIPOS[tipo][0]).defaultBlockState(),
      oreBloco(ORE_TIPOS[tipo][1]).defaultBlockState()]
  }
  oreEstado.tipoEstado.quartz = [oreBloco('minecraft:nether_quartz_ore').defaultBlockState(),
    oreBloco('minecraft:nether_quartz_ore').defaultBlockState()]
  for (let id in ORE_CRUS) {
    poe(id, { tipo: ORE_CRUS[id][0], cru: oreBloco(ORE_CRUS[id][1]).defaultBlockState() })
  }
  for (let id in ORE_LISTRADAS) poe(id, { listrada: ORE_LISTRADAS[id] })
  oreEstado.mapa = mapa
  oreEstado.stone = oreBloco('minecraft:stone').defaultBlockState()
  oreEstado.deepslate = oreBloco('minecraft:deepslate').defaultBlockState()
  oreEstado.barreira = oreBloco('minecraft:barrier').defaultBlockState()
  oreEstado.pred = s => mapa.containsKey(s)
  oreEstado.pronto = true
  console.info('[minerios] pronto: ' + mapa.size() + ' estados de bloco vigiados')
}

// decide o que fazer com um tipo neste chunk (cache por chunk): null = fica, senão estado novo
function oreDecidir(info, terra, cache) {
  if (info.listrada) {
    return info.listrada[terra] ? null : 'pedra'
  }
  let chave = info.tipo + (info.cru ? '|cru' : info.fundo ? '|fundo' : '|raso')
  if (chave in cache) return cache[chave]
  let r
  if (ORE_FICA[terra][info.tipo]) r = null
  else if (ORE_TRACOS[info.tipo] && Math.random() < ORE_TRACOS[info.tipo]) r = null
  else if (info.cru) r = info.cru
  else if (Math.random() < ORE_CONVERTE) {
    let lista = ORE_TIPICO[terra][info.fundo ? 1 : 0]
    let alvo = lista[Math.floor(Math.random() * lista.length)]
    r = oreEstado.tipoEstado[alvo][info.fundo ? 1 : 0]
  } else r = 'pedra'
  cache[chave] = r
  return r
}

// A seção tem algum minério que precisa trocar neste chunk? (olha só a paleta, sem varrer)
function oreSecaoPrecisa(sec, job) {
  if (sec == null || sec.hasOnlyAir()) return false
  let states = sec.getStates()
  if (!states.maybeHas(oreEstado.pred)) return false
  let precisa = false
  try {
    states.count((st, n) => {
      if (precisa) return
      let idx = oreEstado.mapa.get(st)
      if (idx != null && oreDecidir(oreInfos[Number(idx)], job.terra, job.cache) != null) precisa = true
    })
  } catch (e) {
    return true // sem a contagem, varre a seção inteira
  }
  return precisa
}

// Começa um chunk. Devolve null se ele já foi feito (tem a barreira).
function oreIniciar(level, chunk) {
  let cpos = chunk.getPos()
  let x0 = cpos.x * 16, z0 = cpos.z * 16
  let minY = level.getMinBuildHeight()
  if (chunk.getBlockState(new OreBlockPos(x0, minY, z0)) == oreEstado.barreira) return null
  return { cx: cpos.x, cz: cpos.z, x0: x0, z0: z0, minY: minY, terra: oreTerraDe(x0 + 8, z0 + 8),
    cache: {}, si: 0, y: 0, secOk: false, n: 0 }
}

// Avança o chunk até acabar ou estourar o tempo. 'perdido' = o chunk descarregou no meio.
// O trabalho vai por camada (16x16 blocos), então nenhum tick passa muito do limite.
function oreAvancar(level, job, limite) {
  let fonte = level.getChunkSource()
  let chunk = fonte.getChunkNow(job.cx, job.cz)
  if (chunk == null) return 'perdido'
  let mapa = oreEstado.mapa
  let secoes = chunk.getSections()
  while (job.si < secoes.length) {
    let sec = secoes[job.si]
    if (!job.secOk) {
      if (!oreSecaoPrecisa(sec, job)) { job.si++; continue }
      job.secOk = true
      job.y = 0
    }
    let y = job.y
    let baseY = job.minY + job.si * 16
    for (let z = 0; z < 16; z++) {
      for (let x = 0; x < 16; x++) {
        let idx = mapa.get(sec.getBlockState(x, y, z))
        if (idx == null) continue
        let info = oreInfos[Number(idx)]
        let novo = oreDecidir(info, job.terra, job.cache)
        if (novo == null) continue
        if (typeof novo == 'string') novo = (info.fundo || (info.listrada && baseY + y < 0)) ? oreEstado.deepslate : oreEstado.stone
        // Grava direto na seção (sem Level.setBlock): o setBlock dispara o Sable (física do
        // Aeronautics), que lê chunks vizinhos e trava o servidor na borda da área carregada.
        sec.setBlockState(x, y, z, novo, false)
        fonte.blockChanged(new OreBlockPos(job.x0 + x, baseY + y, job.z0 + z)) // avisa quem já tem o chunk
        job.n++
      }
    }
    chunk.setUnsaved(true)
    job.y++
    if (job.y >= 16) { job.si++; job.secOk = false }
    if (Date.now() >= limite) return false
  }
  // marca o chunk como feito: barreira no canto 0,0 da camada mais baixa (dentro da bedrock)
  if (secoes[0] != null) {
    secoes[0].setBlockState(0, 0, 0, oreEstado.barreira, false)
    fonte.blockChanged(new OreBlockPos(job.x0, job.minY, job.z0))
  }
  chunk.setUnsaved(true)
  return true
}

const MineriosErros = { n: 0 } // erro num handler não pode derrubar o servidor
const oreAtual = { job: null, item: null }
const oreLimpar = [] // chunks de plot do Sable que podem ter a barreira antiga

// cursor da varredura, em chunks, linha por linha (z) dentro do retângulo das regiões
const ORE_CX0 = ORE_REGIOES.x0 * 32, ORE_CX1 = ORE_REGIOES.x1 * 32 + 31
const ORE_CZ0 = ORE_REGIOES.z0 * 32, ORE_CZ1 = ORE_REGIOES.z1 * 32 + 31
const oreVarre = { lido: false, cx: ORE_CX0, cz: ORE_CZ0, acabou: false, fim: false, salvo: 0, sem: 0, largados: 0 }
// chunks em andamento, na ordem do cursor: { cx, cz, fase: 'ler' | 'carregar' | 'pronto', fut, ticket, t0 }
const oreLista = []

function oreLerProgresso() {
  oreVarre.lido = true
  if (typeof JsonIO == 'undefined') { console.error('[minerios] sem JsonIO: o progresso não fica salvo'); return }
  let p = JsonIO.read(ORE_PROGRESSO)
  if (p == null || p.cx == null) return
  oreVarre.cx = Number(p.cx); oreVarre.cz = Number(p.cz); oreVarre.fim = p.fim == true
  oreEstado.feitos = Number(p.feitos || 0); oreEstado.pulados = Number(p.pulados || 0)
  oreEstado.mudados = Number(p.mudados || 0)
}
function oreSalvarProgresso() {
  oreVarre.salvo = Date.now()
  if (typeof JsonIO == 'undefined') return
  let i = oreLista[0] // o mais antigo ainda não terminado: recomeça dele se o servidor reiniciar
  JsonIO.write(ORE_PROGRESSO, { cx: i ? i.cx : oreVarre.cx, cz: i ? i.cz : oreVarre.cz, fim: oreVarre.fim,
    feitos: oreEstado.feitos, pulados: oreEstado.pulados, mudados: oreEstado.mudados })
}
function oreProximo() {
  if (++oreVarre.cx > ORE_CX1) { oreVarre.cx = ORE_CX0; oreVarre.cz++ }
  if (oreVarre.cz > ORE_CZ1) oreVarre.acabou = true
}
function oreMadrugada() {
  let h = (new Date().getUTCHours() + 21) % 24 // Brasília = UTC-3, sem horário de verão
  return h >= ORE_HORA_INI && h < ORE_HORA_FIM
}
function oreSoltar(fonte, item) {
  if (item.ticket) fonte.removeRegionTicket(OreTicket.FORCED, new OreChunkPos(item.cx, item.cz), 0, new OreChunkPos(item.cx, item.cz))
  item.ticket = false
  let k = oreLista.indexOf(item)
  if (k >= 0) oreLista.splice(k, 1)
}
// Para tudo (entrou alguém ou acabou a madrugada): solta os chunks e volta o cursor para o mais
// antigo não terminado, para nada ficar pulado.
function orePausar(fonte) {
  if (oreLista.length == 0 && oreAtual.job == null) return
  if (oreLista.length > 0) { oreVarre.cx = oreLista[0].cx; oreVarre.cz = oreLista[0].cz; oreVarre.acabou = false }
  while (oreLista.length > 0) oreSoltar(fonte, oreLista[0])
  oreAtual.job = null; oreAtual.item = null
  oreSalvarProgresso()
}

NativeEvents.onEvent(OreChunkLoad, event => { try {
  let level = event.getLevel()
  if (level.isClientSide()) return
  if (String(level.getDimension()) != 'minecraft:overworld') return
  let p = event.getChunk().getPos()
  if ((Math.abs(p.x) > ORE_LIMITE_CHUNK || Math.abs(p.z) > ORE_LIMITE_CHUNK) && oreLimpar.length < 1000)
    oreLimpar.push([p.x, p.z])
} catch (e) { if (MineriosErros.n++ < 20) console.error('[minerios] erro: ' + e) } })

// Tira a barreira de marcação de chunks de plot do Sable (só a do canto 0,0 da camada mais baixa).
function oreLimparPlots(level) {
  if (!oreEstado.pronto) orePreparar()
  let ar = oreBloco('minecraft:air').defaultBlockState()
  let minY = level.getMinBuildHeight()
  for (let n = 0; n < 20 && oreLimpar.length > 0; n++) {
    let p = oreLimpar.shift()
    if (level.getChunkSource().getChunkNow(p[0], p[1]) == null) continue
    let pos = new OreBlockPos(p[0] * 16, minY, p[1] * 16)
    if (level.getBlockState(pos) != oreEstado.barreira) continue
    level.setBlock(pos, ar, 2)
    console.info('[minerios] barreira removida do plot do Sable no chunk ' + p[0] + ',' + p[1])
  }
}

// Põe chunks novos na fila e avança leitura/carregamento sem esperar nada.
function oreAndar(level, fonte, agora) {
  while (oreLista.length < ORE_PARALELO && !oreVarre.acabou) {
    let item = { cx: oreVarre.cx, cz: oreVarre.cz, fase: 'ler', fut: null, ticket: false, t0: agora }
    oreProximo()
    if (fonte.getChunkNow(item.cx, item.cz) != null) item.fase = 'pronto'
    else item.fut = fonte.chunkMap.read(new OreChunkPos(item.cx, item.cz)) // só pede; quem lê é a thread de IO
    oreLista.push(item)
  }
  for (let i = oreLista.length - 1; i >= 0; i--) {
    let item = oreLista[i]
    if (item.fase == 'ler') {
      if (!item.fut.isDone()) continue
      let existe = false
      try { existe = item.fut.getNow(null).isPresent() } catch (e) { existe = false }
      if (!existe) { oreVarre.sem++; oreSoltar(fonte, item); continue } // getChunk aqui geraria terreno novo
      let pos = new OreChunkPos(item.cx, item.cz)
      fonte.addRegionTicket(OreTicket.FORCED, pos, 0, pos) // carrega em segundo plano até status FULL
      item.ticket = true; item.fase = 'carregar'; item.t0 = agora
    } else if (item.fase == 'carregar') {
      if (fonte.getChunkNow(item.cx, item.cz) != null) item.fase = 'pronto'
      else if (agora - item.t0 > ORE_TIMEOUT_MS) {
        oreVarre.largados++
        console.warn('[minerios] chunk ' + item.cx + ',' + item.cz + ' não carregou em ' + ORE_TIMEOUT_MS / 1000 + ' s; largado')
        oreSoltar(fonte, item)
      }
    }
  }
}

NativeEvents.onEvent(OreServerTick, event => { try {
  let server = event.getServer()
  if (oreLimpar.length > 0) oreLimparPlots(server.overworld())
  if (oreVarre.fim) return
  if (server.getPlayerCount() > 0 || !oreMadrugada()) {
    if (oreLista.length > 0 || oreAtual.job != null) orePausar(server.overworld().getChunkSource())
    return
  }
  if (!oreVarre.lido) { oreLerProgresso(); if (oreVarre.fim) return }
  if (!oreEstado.pronto) orePreparar()
  let level = server.overworld()
  let fonte = level.getChunkSource()
  let inicio = Date.now()
  let limite = inicio + ORE_ORCAMENTO_MS
  oreAndar(level, fonte, inicio)
  while (Date.now() < limite) {
    if (oreAtual.job == null) {
      let item = null
      for (let i = 0; i < oreLista.length; i++) if (oreLista[i].fase == 'pronto') { item = oreLista[i]; break }
      if (item == null) break
      let chunk = fonte.getChunkNow(item.cx, item.cz)
      let job = chunk == null ? null : oreIniciar(level, chunk)
      if (job == null) { if (chunk != null) oreEstado.pulados++; oreSoltar(fonte, item); continue }
      oreAtual.job = job; oreAtual.item = item
    }
    let r
    try {
      r = oreAvancar(level, oreAtual.job, limite)
    } catch (e) {
      console.error('[minerios] erro no chunk ' + oreAtual.job.cx + ',' + oreAtual.job.cz + ': ' + e)
      r = 'perdido'
    }
    if (r === false) break
    if (r === true) { oreEstado.feitos++; oreEstado.mudados += oreAtual.job.n }
    oreSoltar(fonte, oreAtual.item)
    oreAtual.job = null; oreAtual.item = null
  }
  if (oreVarre.acabou && oreLista.length == 0 && oreAtual.job == null) oreVarre.fim = true
  oreEstado.ms += Date.now() - inicio
  let agora = Date.now()
  if (oreVarre.fim || agora - oreVarre.salvo > 30000) oreSalvarProgresso()
  if (oreVarre.fim || agora - oreEstado.ultimoLog > 60000) {
    oreEstado.ultimoLog = agora
    let total = (ORE_CX1 - ORE_CX0 + 1) * (ORE_CZ1 - ORE_CZ0 + 1)
    let pos = (oreVarre.cz - ORE_CZ0) * (ORE_CX1 - ORE_CX0 + 1) + (oreVarre.cx - ORE_CX0)
    console.info('[minerios] varredura ' + (oreVarre.fim ? 'COMPLETA' : (100 * pos / total).toFixed(1) + '%')
      + ' (chunk ' + oreVarre.cx + ',' + oreVarre.cz + ', ' + oreLista.length + ' em andamento), feitos: ' + oreEstado.feitos
      + ' (+' + oreEstado.pulados + ' já feitos, ' + oreVarre.sem + ' fora do disco, ' + oreVarre.largados + ' largados), blocos trocados: ' + oreEstado.mudados)
  }
} catch (e) { if (MineriosErros.n++ < 20) console.error('[minerios] erro: ' + e) } })
