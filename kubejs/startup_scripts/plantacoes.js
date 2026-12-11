// Plantações por terra (doc, aba "Agricultura e animais").
// Cada tentativa de crescimento passa por aqui; o script só BLOQUEIA (nunca força crescer),
// então o Serene Seasons continua mandando nas estações.
//  - Só no Overworld. A terra é a ilha mais próxima (veja ILHAS).
//  - Precisa de céu aberto.
//  - 70% de chance base por passo (30% mais lento que vanilla).
//  - Tabela abaixo = chance extra por terra. Sem entrada = 0 (não cresce ali).
//  - Qualquer outra planta com tag minecraft:crops (inclusive de mods) só cresce no Breadbasket.

const CropGrowPre = Java.loadClass('net.neoforged.neoforge.event.level.block.CropGrowEvent$Pre')
const Result = Java.loadClass('net.neoforged.neoforge.event.level.block.CropGrowEvent$Pre$Result')
const BlockTags = Java.loadClass('net.minecraft.tags.BlockTags')

// Terra = ilha mais próxima (centros das 5 ilhas da seed 17). Entre ilhas há >1100 blocos de mar.
const ILHAS = [
  [623, -1876, 'spider'],   // T1 Spiderholme
  [-4197, 2535, 'outer'],   // T2 Outer Isles + Burning Isle
  [1598, 3470, 'bread'],    // T3 Breadbasket (spawn)
  [6590, 5354, 'north'],    // T4 Northlands
  [-4606, 9337, 'rain'],    // T5 Rainlands
]
function terraDe(x, z) {
  let melhor = null, dmin = Infinity
  for (let i = 0; i < ILHAS.length; i++) {
    let dx = x - ILHAS[i][0], dz = z - ILHAS[i][1]
    let d = dx * dx + dz * dz
    if (d < dmin) { dmin = d; melhor = ILHAS[i][2] }
  }
  return melhor
}

const BATATA = { outer: 0.2, north: 1, spider: 1, bread: 1, rain: 1 }
const REGRAS = {
  'minecraft:wheat': { bread: 1, rain: 0.01 },
  'minecraft:potatoes': BATATA,
  'minecraft:beetroots': BATATA,
  'minecraft:carrots': { bread: 1 },
  'minecraft:sugar_cane': { bread: 1 },
  'minecraft:melon_stem': { bread: 1 },
  'minecraft:pumpkin_stem': { spider: 1 },
}
const SO_BREADBASKET = { bread: 1 }

const CHANCE_BASE = 0.7
// Rhino (KubeJS) reaproveita o valor de `const` entre chamadas do mesmo callback:
// dentro do handler use sempre `let`.

const PlantacoesErros = { n: 0 } // erro num handler não pode derrubar o servidor

NativeEvents.onEvent(CropGrowPre, event => { try {
  if (event.getResult() == Result.DO_NOT_GROW) return
  let level = event.getLevel()
  let pos = event.getPos()
  let state = event.getState()

  if (String(level.getDimension()) != 'minecraft:overworld') return
  let terra = terraDe(pos.getX(), pos.getZ())

  let id = String(state.getBlock().builtInRegistryHolder().key().location())
  let regra = REGRAS[id]
  if (!regra) {
    if (!state.getTags().anyMatch(t => t.equals(BlockTags.CROPS))) return // kelp, bambu, cacto, frutinhas etc.: sem regra
    regra = SO_BREADBASKET
  }

  let chance = (regra[terra] || 0) * CHANCE_BASE
  if (chance <= 0 || !level.canSeeSky(pos.above()) || Math.random() >= chance) {
    event.setResult(Result.DO_NOT_GROW)
  }
} catch (e) { if (PlantacoesErros.n++ < 20) console.error('[plantacoes] erro: ' + e) } })
