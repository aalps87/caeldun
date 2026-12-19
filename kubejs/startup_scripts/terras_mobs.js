// Mobs por terra (só no Overworld). Terra = ilha mais próxima.
//  - Ovelhas só nascem nas Outer Isles (T2), Northlands (T4) e Rainlands (T5).
//    Ovelhas que vieram da geração do mundo e estão fora dessas terras somem na primeira vez
//    que o chunk carrega. Ovelhas com nome, presas na guia, criadas, de ovo ou levadas por
//    jogador ficam marcadas com a tag caeldun_ok e nunca são removidas.
//  - Blazes: na T2 (Outer Isles + Burning Isle), parte dos monstros que nasceriam à noite/no
//    escuro vira blaze.

const MobPositionCheck = Java.loadClass('net.neoforged.neoforge.event.entity.living.MobSpawnEvent$PositionCheck')
const MobPositionResult = Java.loadClass('net.neoforged.neoforge.event.entity.living.MobSpawnEvent$PositionCheck$Result')
const MobJoinLevel = Java.loadClass('net.neoforged.neoforge.event.entity.EntityJoinLevelEvent')
const MobServerTick = Java.loadClass('net.neoforged.neoforge.event.tick.ServerTickEvent$Post')
const MobEntityType = Java.loadClass('net.minecraft.world.entity.EntityType')
const MobCategory = Java.loadClass('net.minecraft.world.entity.MobCategory')
const MobSpawnType = Java.loadClass('net.minecraft.world.entity.MobSpawnType')

const MOB_ILHAS = [
  [623, -1876, 'spider'], [-4197, 2535, 'outer'], [1598, 3470, 'bread'],
  [6590, 5354, 'north'], [-4606, 9337, 'rain'],
]
function mobTerraDe(x, z) {
  let melhor = null, dmin = Infinity
  for (let i = 0; i < MOB_ILHAS.length; i++) {
    let dx = x - MOB_ILHAS[i][0], dz = z - MOB_ILHAS[i][1]
    let d = dx * dx + dz * dz
    if (d < dmin) { dmin = d; melhor = MOB_ILHAS[i][2] }
  }
  return melhor
}
function mobNoOverworld(level) {
  return String(level.getLevel().getDimension()) == 'minecraft:overworld'
}

const OVELHA_TERRAS = { outer: true, north: true, rain: true }
const OVELHA_TAG = 'caeldun_ok'
const BLAZE_TERRA = 'outer'
const BLAZE_CHANCE = 0.12

const blazesPendentes = []

const MobsErros = { n: 0 } // erro num handler não pode derrubar o servidor

NativeEvents.onEvent(MobPositionCheck, event => { try {
  let mob = event.getEntity()
  let level = event.getLevel()
  if (!mobNoOverworld(level)) return
  let tipo = mob.getType()
  let terra = mobTerraDe(event.getX(), event.getZ())

  if (tipo == MobEntityType.SHEEP) {
    if (!OVELHA_TERRAS[terra]) event.setResult(MobPositionResult.FAIL)
    return
  }

  if (terra == BLAZE_TERRA && event.getSpawnType() == MobSpawnType.NATURAL
      && tipo != MobEntityType.BLAZE && tipo.getCategory() == MobCategory.MONSTER
      && Math.random() < BLAZE_CHANCE) {
    event.setResult(MobPositionResult.FAIL)
    if (blazesPendentes.length < 50) {
      blazesPendentes.push([level.getLevel(), event.getX(), event.getY(), event.getZ()])
    }
  }
} catch (e) { if (MobsErros.n++ < 20) console.error('[mobs] erro: ' + e) } })

NativeEvents.onEvent(MobJoinLevel, event => { try {
  let ent = event.getEntity()
  if (ent.getType() != MobEntityType.SHEEP) return
  if (ent.getTags().contains(OVELHA_TAG)) return
  let level = event.getLevel()
  if (level.isClientSide()) return
  if (event.loadedFromDisk() && String(level.getDimension()) == 'minecraft:overworld'
      && !OVELHA_TERRAS[mobTerraDe(ent.getX(), ent.getZ())]
      && !ent.hasCustomName() && !ent.isLeashed() && !ent.isPassenger()) {
    event.setCanceled(true) // ovelha da geração do mundo fora das terras de ovelha
    return
  }
  ent.addTag(OVELHA_TAG)
} catch (e) { if (MobsErros.n++ < 20) console.error('[mobs] erro: ' + e) } })

NativeEvents.onEvent(MobServerTick, event => { try {
  if (blazesPendentes.length == 0) return
  let fila = blazesPendentes.splice(0, blazesPendentes.length)
  for (let i = 0; i < fila.length; i++) {
    let p = fila[i]
    let blaze = MobEntityType.BLAZE.create(p[0])
    if (blaze == null) continue
    blaze.moveTo(p[1], p[2], p[3], Math.random() * 360, 0)
    if (p[0].noCollision(blaze)) p[0].addFreshEntity(blaze)
  }
} catch (e) { if (MobsErros.n++ < 20) console.error('[mobs] erro: ' + e) } })
