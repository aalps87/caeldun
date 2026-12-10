// Mostra em qual terra o jogador está (só no Overworld). Terra = ilha mais próxima, a mesma
// regra de terras_minerios.js, terras_mobs.js e plantacoes.js. O F3 mostra o bioma do
// Terralith, que não tem nada a ver com a terra.
//  - Ao entrar numa terra (ou no servidor), aparece um título na tela.
//  - Com bússola ou mapa na mão, a barra de ação mostra a terra o tempo todo.

const AvisoServerTick = Java.loadClass('net.neoforged.neoforge.event.tick.ServerTickEvent$Post')
const AvisoComponent = Java.loadClass('net.minecraft.network.chat.Component')
const AvisoTitulo = Java.loadClass('net.minecraft.network.protocol.game.ClientboundSetTitleTextPacket')
const AvisoSubtitulo = Java.loadClass('net.minecraft.network.protocol.game.ClientboundSetSubtitleTextPacket')
const AvisoTempos = Java.loadClass('net.minecraft.network.protocol.game.ClientboundSetTitlesAnimationPacket')
const AvisoRegistries = Java.loadClass('net.minecraft.core.registries.BuiltInRegistries')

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
  let a = String(AvisoRegistries.ITEM.getKey(p.getMainHandItem().getItem()))
  let b = String(AvisoRegistries.ITEM.getKey(p.getOffhandItem().getItem()))
  return AVISO_ITENS[a] || AVISO_ITENS[b]
}

const avisoUltima = {}  // uuid -> terra
const Aviso = { tick: 0, erros: 0 }

NativeEvents.onEvent(AvisoServerTick, event => { try {
  if (++Aviso.tick % 20 != 0) return
  let jogadores = event.getServer().getPlayerList().getPlayers()
  let vistos = {}
  for (let i = 0; i < jogadores.size(); i++) {
    let p = jogadores.get(i)
    let id = String(p.getStringUUID())
    vistos[id] = true
    if (String(p.level().dimension().location()) != 'minecraft:overworld') {
      avisoUltima[id] = null
      continue
    }
    let terra = avisoTerraDe(p.getX(), p.getZ())
    let n = AVISO_NOMES[terra]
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
} catch (e) { if (Aviso.erros++ < 20) console.error('[aviso] erro: ' + e) } })
