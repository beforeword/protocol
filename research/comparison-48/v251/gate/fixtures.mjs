// Test plans from ../../v25/host/test.mjs with number omitted.
// Fixed scalar spans on item.question. Columns are id, en start/end, ru start/end.
// These are explicit caller decisions for test fixtures. No prompt parser is used.
const openSpans = [
  ['Q01',5,18,8,16],     ['Q02',8,13,10,16],  ['Q03',8,12,10,15],  ['Q04',5,17,14,23],
  ['Q05',20,28,21,25],   ['Q06',9,17,6,10],   ['Q07',12,17,10,13], ['Q08',8,17,10,23],
  ['Q09',8,19,10,20],    ['Q10',8,15,10,16],  ['Q11',8,17,10,15],  ['Q12',8,15,10,20],
  ['Q13',8,17,10,22],    ['Q14',9,17,10,16],  ['Q15',8,12,10,21],  ['Q16',5,9,14,19],
  ['Q17',10,14,10,14],   ['Q18',10,20,10,15], ['Q19',11,16,12,20], ['Q20',8,18,10,20],
  ['Q25',5,8,14,17],     ['Q26',5,14,8,20],   ['Q27',16,26,14,23], ['Q28',8,13,10,16],
  ['Q29',8,12,10,16],    ['Q30',8,13,10,16],  ['Q31',8,31,10,33],  ['Q32',8,18,10,18],
  ['Q33',8,12,10,15],    ['Q34',8,13,10,16],  ['Q35',8,13,10,24],  ['Q36',9,11,11,14],
]
const declines = new Set(['Q01','Q02','Q04','Q15','Q16','Q25','Q26','Q27','Q32','Q33'])
// Each fixture specifies caller metadata only. The host receives neither the
// question ID nor an expected string. Secondary spans take the final two offsets.
const tasks = [
  ['Q21','copy',     [53,65],       [51,65]],
  ['Q22','length',   [25,30],       [22,25]],
  ['Q23','contains', [6,10,32,33],  [27,32,15,16]],
  ['Q24','add',      [17,18,21,22], [13,14,17,18],{radix:2}],
  ['Q37','copy',     [50,64],       [40,57]],
  ['Q38','countField',[35,47,21,23],[46,60,31,34]],
  ['Q39','hyphenate',[4,13],        [10,22]],
  ['Q40','copy',     [6,13],        [10,17]],
  ['Q41','hasField', [31,53,6,19],  [35,51,15,23]],
  ['Q42','upperFirst',[37,47],      [10,20]],
  ['Q43','scope',    [38,57],       [33,49],{available:'report',required:'report',format:'bit'}],
  ['Q44','scope',    [38,57],       [33,49],{available:'report',required:'performance',format:'bit'}],
  ['Q45','field',    [16,28],       [13,30],{position:2}],
  ['Q46','scope',    [6,18],        [18,35],{available:'dispatch_report',required:'receipt'}],
  ['Q47','field',    [31,57],       [34,59],{position:'last'}],
  ['Q48','reverse',  [24,29],       [39,42]],
]
const plans = new Map()
for (const [id,enA,enB,ruA,ruB] of openSpans) {
  for (const [language,start,end] of [['en',enA,enB],['ru',ruA,ruB]]) {
    plans.set(id+'-'+language,{operation:'form', language, start, end,
      decline:declines.has(id)})
  }
}
for (const [id,operation,en,ru,options] of tasks) {
  for (const [lang,[start,end,otherStart,otherEnd]] of [['en',en],['ru',ru]]) {
    const select = {operation, start, end, ...options}
    if (otherStart!==undefined) Object.assign(select,{otherStart,otherEnd})
    if (['hasField','contains','scope'].includes(operation)) select.format ??= lang
    plans.set(id+'-'+lang,select)
  }
}
export { plans }
