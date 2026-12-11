// Eras do Caeldun (doc, aba Plano geral):
//  - Mecânica: livre desde o início.
//  - Industrial: travada pela geografia (zinco só em Spiderholme, quartzo só nas Northlands).
//  - Artilharia e voo: blaze burner exige blaze, que só existe na Burning Isle.
//    Voo (balões e levitita) fica sem receita até o admin pôr voo_liberado=true
//    em kubejs/config/caeldun.json e rodar /reload.
// Hélices e velas continuam liberadas: navios na água precisam delas.
// Submarino (Create Deep Seas) não existe no Caeldun, nem depois do voo: não combina com o mapa.
// Barcos, velas, âncora, leme, boias e flutuadores do mod continuam liberados.

const cfg = JsonIO.read('kubejs/config/caeldun.json') || {}
const vooLiberado = cfg.voo_liberado === true

const ITENS_DE_VOO = [
  /^aeronautics:.*_envelope$/,
  'aeronautics:adjustable_burner',
  'aeronautics:steam_vent',
]
// levitita é fluido (balde), então sai pelo id da receita de mistura
const RECEITAS_DE_VOO = ['aeronautics:mixing/levitite_blend']

const ITENS_DE_SUBMARINO = [
  'ballast_tank', 'ballast_vent', 'pump_controller', 'submarine_propeller', 'water_thruster',
  'copper_pressurizer', 'iron_pressurizer', 'glass_pressurizer', 'oxygene_diffuser', 'electrolyzer',
  'decompression_chamber', 'barometer', 'sonar', 'command_sub', 'industrial_alarm', 'underwater_mine',
  'pressure_goggles', 'diving_chestplate', 'diving_leggings',
].map(id => 'create_submarine:' + id)

ServerEvents.recipes(event => {
  ITENS_DE_SUBMARINO.forEach(item => event.remove({ output: item }))
  console.info('[caeldun] submarino bloqueado: receitas do Create Deep Seas removidas')
  if (vooLiberado) {
    console.info('[caeldun] voo liberado')
    return
  }
  ITENS_DE_VOO.forEach(item => event.remove({ output: item }))
  RECEITAS_DE_VOO.forEach(id => event.remove({ id: id }))
  console.info('[caeldun] voo bloqueado: receitas de balão e levitita removidas')
})
