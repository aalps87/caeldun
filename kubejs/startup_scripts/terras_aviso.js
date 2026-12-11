// Mostra em qual terra o jogador está (só no Overworld). Terra = ilha mais próxima, a mesma
// regra de terras_minerios.js, terras_mobs.js e plantacoes.js. O F3 mostra o bioma do
// Terralith, que não tem nada a ver com a terra.
//  - Ao entrar numa terra (ou no servidor), aparece um título na tela.
//  - Com bússola ou mapa na mão, a barra de ação mostra a terra o tempo todo.
//  - Barra no topo da tela (estilo bossbar) com o nome da terra, o tempo todo no Overworld (some no Nether/End).
//  No Rhino do KubeJS, p.level é o mundo (propriedade) e getStringUUID não existe:
//  usamos p.username, p.level.getDimension() e item.getId(), como os outros scripts.

const AvisoServerTick = Java.loadClass('net.neoforged.neoforge.event.tick.ServerTickEvent$Post')
const AvisoComponent = Java.loadClass('net.minecraft.network.chat.Component')
const AvisoTitulo = Java.loadClass('net.minecraft.network.protocol.game.ClientboundSetTitleTextPacket')
const AvisoSubtitulo = Java.loadClass('net.minecraft.network.protocol.game.ClientboundSetSubtitleTextPacket')
const AvisoTempos = Java.loadClass('net.minecraft.network.protocol.game.ClientboundSetTitlesAnimationPacket')
const AvisoRegistries = Java.loadClass('net.minecraft.core.registries.BuiltInRegistries')
const AvisoBarra = Java.loadClass('net.minecraft.server.level.ServerBossEvent')
const AvisoCor = Java.loadClass('net.minecraft.world.BossEvent$BossBarColor')
const AvisoEstilo = Java.loadClass('net.minecraft.world.BossEvent$BossBarOverlay')
const AvisoLista = Java.loadClass('java.util.ArrayList')

const AVISO_ILHAS = [
  [623, -1876, 'spider'], [-4197, 2535, 'outer'], [1598, 3470, 'bread'],
  [6590, 5354, 'north'], [-4606, 9337, 'rain'],
]
const AVISO_NOMES = {
  spider: ['§5', 'Spiderholme Isles', 'lápis, zinco e abóbora'],
  outer: ['§f', 'Outer Isles', 'ouro, diamante e redstone'],
  bread: ['§6', 'Breadbasket', 'cobre, esmeralda e trigo'],
  north: ['§b', 'Northlands', 'carvão e quartzo'],
  rain: ['§a', 'Rainlands', 'ferro'],
}
const AVISO_CORES = { spider: 'PURPLE', outer: 'WHITE', bread: 'YELLOW', north: 'BLUE', rain: 'GREEN' }
const avisoBarras = {}  // terra -> ServerBossEvent (uma por terra; cada jogador vê só a da terra onde está)
Object.keys(AVISO_NOMES).forEach(t => {
  let b = new AvisoBarra(AvisoComponent.literal(AVISO_NOMES[t][0] + AVISO_NOMES[t][1]), AvisoCor.valueOf(AVISO_CORES[t]), AvisoEstilo.PROGRESS)
  b.setProgress(1.0)
  avisoBarras[t] = b
})
const AVISO_ITENS = {
  'minecraft:compass': true, 'minecraft:recovery_compass': true,
  'minecraft:filled_map': true, 'minecraft:map': true,
}

function avisoTerraDe(x, z) {
  let melhor = null, dmin = Infinity
  for (let i = 0; i < AVISO_ILHAS.length; i++) {
    let dx = x - AVISO_ILHAS[i][0], dz = z - AVISO_ILHAS[i][1]
    let d = dx * dx + dz * dz
    if (d < dmin) { dmin = d; melhor = AVISO_ILHAS[i][2] }
  }
  return melhor
}
function avisoSegura(p) {
  let a = String(p.getMainHandItem().getId())
  let b = String(p.getOffhandItem().getId())
  return AVISO_ITENS[a] || AVISO_ITENS[b]
}

const avisoUltima = {}  // nome -> terra
const Aviso = { tick: 0, erros: 0 }

NativeEvents.onEvent(AvisoServerTick, event => { try {
  if (++Aviso.tick % 20 != 0) return
  let jogadores = event.getServer().getPlayerList().getPlayers()
  let vistos = {}
  let terraDe = {}  // nome -> terra (null fora do Overworld)
  for (let i = 0; i < jogadores.size(); i++) {
    let p = jogadores.get(i)
    let id = String(p.username)
    vistos[id] = true
    if (String(p.level.getDimension()) != 'minecraft:overworld') {
      avisoUltima[id] = null
      terraDe[id] = null
      continue
    }
    let terra = avisoTerraDe(p.getX(), p.getZ())
    let n = AVISO_NOMES[terra]
    terraDe[id] = terra
    if (avisoUltima[id] != terra) {
      avisoUltima[id] = terra
      let con = p.connection
      con.send(new AvisoTempos(10, 60, 20))
      con.send(new AvisoSubtitulo(AvisoComponent.literal('§7Terra de ' + n[2])))
      con.send(new AvisoTitulo(AvisoComponent.literal(n[0] + n[1])))
    }
    if (avisoSegura(p)) {
      p.displayClientMessage(AvisoComponent.literal(
        n[0] + n[1] + '§7  ·  x ' + Math.floor(p.getX()) + ', z ' + Math.floor(p.getZ())), true)
    }
  }
  Object.keys(avisoUltima).forEach(k => { if (!vistos[k]) delete avisoUltima[k] })
  // barras: cada jogador só na barra da terra dele; quem saiu do servidor ou do Overworld sai das barras
  Object.keys(avisoBarras).forEach(t => {
    let b = avisoBarras[t]
    let nela = new AvisoLista(b.getPlayers())
    for (let i = 0; i < nela.size(); i++) {
      let q = nela.get(i)
      if (terraDe[String(q.username)] !== t || !jogadores.contains(q)) b.removePlayer(q)
    }
    for (let i = 0; i < jogadores.size(); i++) {
      let q = jogadores.get(i)
      if (terraDe[String(q.username)] === t && !b.getPlayers().contains(q)) b.addPlayer(q)
    }
  })
} catch (e) { if (Aviso.erros++ < 20) console.error('[aviso] erro: ' + e) } })
