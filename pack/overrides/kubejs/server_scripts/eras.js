// Eras do Caeldun (doc, aba Plano geral):
//  - Mecânica: livre desde o início.
//  - Industrial: travada pela geografia (zinco só em Spiderholme, quartzo só nas Northlands).
//  - Artilharia e voo: blaze burner exige blaze, que só existe na Burning Isle.
//    Voo (balões e levitita) fica sem receita até o admin pôr voo_liberado=true
//    em kubejs/config/caeldun.json e rodar /reload.
// Hélices e velas continuam liberadas: navios na água precisam delas.

const cfg = JsonIO.read('kubejs/config/caeldun.json') || {}
const vooLiberado = cfg.voo_liberado === true

const ITENS_DE_VOO = [
  /^aeronautics:.*_envelope$/,
  'aeronautics:adjustable_burner',
  'aeronautics:steam_vent',
]
// levitita é fluido (balde), então sai pelo id da receita de mistura
const RECEITAS_DE_VOO = ['aeronautics:mixing/levitite_blend']

ServerEvents.recipes(event => {
  if (vooLiberado) {
    console.info('[caeldun] voo liberado')
    return
  }
  ITENS_DE_VOO.forEach(item => event.remove({ output: item }))
  RECEITAS_DE_VOO.forEach(id => event.remove({ id: id }))
  console.info('[caeldun] voo bloqueado: receitas de balão e levitita removidas')
})
