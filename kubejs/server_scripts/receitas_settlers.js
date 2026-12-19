// Receitas dos itens de startup_scripts/itens_settlers.js.

const COZINHAVEIS = ['trout', 'pike', 'perch', 'mackerel', 'wrasse', 'gurnard', 'dogfish',
  'squid_meat', 'snail_meat', 'bullfrog_meat', 'horse_meat']

ServerEvents.recipes(event => {
  COZINHAVEIS.forEach(n => {
    let cru = `caeldun:raw_${n}`, cozido = `caeldun:cooked_${n}`
    event.smelting(cozido, cru).xp(0.35)
    event.smoking(cozido, cru).xp(0.35)
    event.campfireCooking(cozido, cru).xp(0.35)
  })

  // Diamondium (doc): 4 sucatas compactadas viram minério, que vai à fornalha.
  event.shapeless('caeldun:diamondium_ore', ['4x caeldun:diamondium_scrap'])
  event.smelting('caeldun:diamondium_ingot', 'caeldun:diamondium_ore').xp(1)
  event.blasting('caeldun:diamondium_ingot', 'caeldun:diamondium_ore').xp(1)
  event.smelting('caeldun:diamondium_ingot', 'caeldun:deepslate_diamondium_ore').xp(1)
  event.blasting('caeldun:diamondium_ingot', 'caeldun:deepslate_diamondium_ore').xp(1)
  event.shaped('caeldun:diamondium_block', ['III', 'III', 'III'], { I: 'caeldun:diamondium_ingot' })
  event.shapeless('9x caeldun:diamondium_ingot', ['caeldun:diamondium_block'])

  let I = 'caeldun:diamondium_ingot', S = 'minecraft:stick'
  let ferramentas = {
    sword: [' I ', ' I ', ' S '], spear: ['  I', ' S ', 'S  '],
    axe: ['II ', 'IS ', ' S '], pickaxe: ['III', ' S ', ' S '],
    shovel: [' I ', ' S ', ' S '], hoe: ['II ', ' S ', ' S '],
    helmet: ['III', 'I I'], chestplate: ['I I', 'III', 'III'],
    leggings: ['III', 'I I', 'I I'], boots: ['I I', 'I I'],
  }
  Object.keys(ferramentas).forEach(f =>
    // o vanilla recusa chave que não aparece no padrão (armaduras não usam graveto)
    event.shaped(`caeldun:diamondium_${f}`, ferramentas[f],
      ferramentas[f].join('').includes('S') ? { I: I, S: S } : { I: I }))

  event.smelting('caeldun:cured_braeleaf', 'caeldun:braeleaf').xp(0.1)
  event.shapeless('caeldun:braeleaf_roll', ['caeldun:cured_braeleaf', 'minecraft:paper'])
  event.campfireCooking('caeldun:lit_braeleaf_roll', 'caeldun:braeleaf_roll')  // acende na fogueira
  event.smelting('caeldun:hardtack', 'minecraft:bread').xp(0.1)
  event.shapeless('caeldun:marrow_seeds', ['caeldun:marrow_chunk'])
  event.shaped('caeldun:glistering_marrow', ['NNN', 'NMN', 'NNN'],
    { N: 'minecraft:gold_nugget', M: 'caeldun:marrow_chunk' })
  event.shaped('caeldun:diamondium_horse_armor', ['I I', 'III', 'I I'], { I: I })
  // Sela: o vanilla não tem receita. 5 couros, 1 linha e 2 barras de ferro (fivelas).
  event.shaped('minecraft:saddle', ['LLL', 'LSL', 'F F'],
    { L: 'minecraft:leather', S: 'minecraft:string', F: 'minecraft:iron_ingot' })

  // despensa: água do mar (o balde de água volta vazio), que ferve e vira sal
  event.shapeless('caeldun:salt_water_bucket', ['minecraft:water_bucket', 'minecraft:kelp'])
  event.smelting('3x caeldun:salt', 'caeldun:salt_water_bucket').xp(0.1)
  event.campfireCooking('3x caeldun:salt', 'caeldun:salt_water_bucket')
  event.shapeless('caeldun:curdled_milk', ['minecraft:milk_bucket', 'caeldun:salt'])

  // cervejaria: mosto (garrafa + grãos) e vinho (garrafa + uvas)
  let B = 'minecraft:glass_bottle'
  let mostos = {
    grain: ['minecraft:wheat', 'minecraft:wheat', 'minecraft:wheat'],
    white: ['farmersdelight:rice', 'farmersdelight:rice', 'farmersdelight:rice'],
    golden: ['farm_and_charm:barley', 'farm_and_charm:barley', 'farm_and_charm:barley'],
    red: ['minecraft:sweet_berries', 'minecraft:sweet_berries', 'minecraft:sweet_berries'],
    brown: ['farm_and_charm:oat', 'farm_and_charm:oat', 'farm_and_charm:oat'],
    dark: ['minecraft:wheat', 'minecraft:wheat', 'minecraft:cocoa_beans'],
  }
  Object.keys(mostos).forEach(c =>
    event.shapeless(`caeldun:${c}_slurry`, [B].concat(mostos[c])))
  event.shapeless('caeldun:light_wine', [B, '3x caeldun:white_grapes'])
  event.shapeless('caeldun:wine', [B, '3x caeldun:red_grapes'])
  event.shapeless('caeldun:wine', [B, '3x caeldun:grapes']).id('caeldun:wine_from_grapes')
  event.shapeless('caeldun:molotov_cocktail', ['caeldun:light_wine', 'minecraft:string', 'caeldun:blubber'])

  // construção
  event.shapeless('2x caeldun:bog_sand', ['minecraft:sand', 'minecraft:mud'])
  event.shapeless('3x caeldun:cob', ['minecraft:mud', 'minecraft:mud', 'farmersdelight:straw'])
})
