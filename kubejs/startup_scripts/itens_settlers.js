// Itens do Settlers que nenhum mod do pack tem (doc, seção "Itens e texturas").
// Texturas: kubejs/assets/caeldun/textures/, geradas por tools/texturas.py a partir das vanilla.
// Receitas: server_scripts/receitas_settlers.js.

const ArmorType = Java.loadClass('net.minecraft.world.item.ArmorItem$Type')
const HashMap = Java.loadClass('java.util.HashMap')

// [id, fome cru, saturação cru, fome cozido, saturação cozido]
const PROTEINAS = [
  ['trout', 2, 0.1, 6, 0.6], ['pike', 2, 0.1, 6, 0.6], ['perch', 2, 0.1, 5, 0.6],
  ['mackerel', 2, 0.1, 6, 0.8], ['wrasse', 1, 0.1, 5, 0.6], ['gurnard', 2, 0.1, 6, 0.6],
  ['dogfish', 2, 0.1, 6, 0.6],
  ['squid_meat', 1, 0.1, 3, 0.6],          // pouca proteína
  ['snail_meat', 2, 0.3, 8, 0.8],          // muito nutritiva
  ['bullfrog_meat', 2, 0.3, 6, 0.6],
  ['horse_meat', 3, 0.3, 8, 0.8],
]

StartupEvents.registry('armor_material', e => {
  let defesa = new HashMap()
  defesa.put(ArmorType.BOOTS, 3)
  defesa.put(ArmorType.LEGGINGS, 6)
  defesa.put(ArmorType.CHESTPLATE, 8)
  defesa.put(ArmorType.HELMET, 3)
  defesa.put(ArmorType.BODY, 11)
  // equivalente ao diamante; camadas em textures/models/armor/diamondium_layer_{1,2}.png
  e.create('caeldun:diamondium').defense(defesa).enchantmentValue(10).toughness(2)
})

StartupEvents.registry('item', e => {
  PROTEINAS.forEach(p => {
    e.create(`caeldun:raw_${p[0]}`).food(p[1], p[2])
    e.create(`caeldun:cooked_${p[0]}`).food(p[3], p[4])
  })

  // despensa
  e.create('caeldun:hardtack').food(5, 0.6)
  e.create('caeldun:salt')
  e.create('caeldun:curdled_milk').maxStackSize(1)
  e.create('caeldun:salt_water_bucket').maxStackSize(1)

  // lavoura
  e.create('caeldun:marrow_chunk').food(2, 0.3)
  e.create('caeldun:glistering_marrow')
  e.create('caeldun:marrow_seeds')
  e.create('caeldun:mugwort')
  e.create('caeldun:hazel').burnTime(100)
  e.create('caeldun:red_willow_cutting')
  e.create('caeldun:grapevine_cutting')
  e.create('caeldun:grapes').food(2, 0.1)
  e.create('caeldun:red_grapes').food(2, 0.1)
  e.create('caeldun:white_grapes').food(2, 0.1)

  // braeleaf
  e.create('caeldun:braeleaf')
  e.create('caeldun:cured_braeleaf')
  e.create('caeldun:braeleaf_roll')
  e.create('caeldun:lit_braeleaf_roll').maxStackSize(1)

  // cervejaria (cerveja, cidra e hidromel vêm dos mods)
  ;['grain', 'white', 'golden', 'red', 'brown', 'dark'].forEach(c =>
    e.create(`caeldun:${c}_slurry`).maxStackSize(1))
  e.create('caeldun:light_wine').maxStackSize(16)
  e.create('caeldun:wine').maxStackSize(16)
  e.create('caeldun:molotov_cocktail').maxStackSize(16)

  // diamondium: ferramentas no tier do diamante
  e.create('caeldun:diamondium_scrap')
  e.create('caeldun:diamondium_ingot')
  e.create('caeldun:diamondium_sword', 'sword').tier('diamond')
  e.create('caeldun:diamondium_spear', 'sword').tier('diamond')
  e.create('caeldun:diamondium_axe', 'axe').tier('diamond')
  e.create('caeldun:diamondium_pickaxe', 'pickaxe').tier('diamond')
  e.create('caeldun:diamondium_shovel', 'shovel').tier('diamond')
  e.create('caeldun:diamondium_hoe', 'hoe').tier('diamond')
  ;['helmet', 'chestplate', 'leggings', 'boots'].forEach(p =>
    e.create(`caeldun:diamondium_${p}`, p).material('caeldun:diamondium'))
  // textura no cavalo: textures/entity/horse/armor/horse_armor_diamondium.png
  e.create('caeldun:diamondium_horse_armor', 'animal_armor').material('caeldun:diamondium')

  // outros
  e.create('caeldun:crystalline_tear')
  e.create('caeldun:blubber').burnTime(800)
  ;['lesser_celandine', 'foxglove', 'wood_anemone', 'bluebell', 'thrift'].forEach(f =>
    e.create(`caeldun:${f}`))
})

StartupEvents.registry('block', e => {
  e.create('caeldun:diamondium_ore').stoneSoundType().hardness(3).resistance(3).requiresTool()
    .tagBlock('minecraft:mineable/pickaxe').tagBlock('minecraft:needs_iron_tool')
  e.create('caeldun:deepslate_diamondium_ore').stoneSoundType().hardness(4.5).resistance(3).requiresTool()
    .tagBlock('minecraft:mineable/pickaxe').tagBlock('minecraft:needs_iron_tool')
  e.create('caeldun:diamondium_block').stoneSoundType().hardness(5).resistance(6).requiresTool()
    .tagBlock('minecraft:mineable/pickaxe').tagBlock('minecraft:needs_iron_tool')
  e.create('caeldun:bog_sand').sandSoundType().hardness(0.5).tagBlock('minecraft:mineable/shovel')
  e.create('caeldun:cob').gravelSoundType().hardness(1).tagBlock('minecraft:mineable/shovel')
})
