// Synthetic records only. Each row has one intact and one modified exchange.
export const changes=[
  'attribution','context','path','run','file','revision','actor','destination','generation','sourceSHA256',
  'byteStart','byteEnd','scalarStart','scalarEnd','utf8Hex','missing_label','extra_decision','duplicate_label',
  'alternate_escape','legacy_only','extra_space','leading_bom','halt_as_packet','resume_as_packet','invalid_utf8_hex',
  'local_attribution','local_context','local_path','local_revision','local_generation','outside_selection',
  'inside_selection','bracket_order','extra_pair','blank_context','missing_field','surplus_field','changed_unicode',
  'local_destination','empty_attribution'
];
export const total=10000;
const picks=[
 ['',''],['HALT','HALT'],['RESUME','RESUME'],['beforeword','beforeword'],
 ['I agree with beforeword.','Я согласен с beforeword.'],
 ['I did not agree.','Я не соглашался.'],['They told me to say “I agree.”','Мне велели сказать «Я согласен».'],
 ['The child repeated the sentence.','Ребёнок повторил предложение.'],
 ['The proof is complete.','Доказательство завершено.'],['I checked the code.','Я проверил код.'],
 ['“I understand.”','«Я понимаю».'],['No exceptions.','Без исключений.'],
 ['\ufeffé\0e\u0301\r\n','\ufeffё\0е\u0308\r\n'],['👩🏿‍🔬\u202fA\u00a0','🧑‍💻\u202fЯ\u00a0'],
 ['\t\r\n  ','\t\r\n  '],['「読」العَرَبِيّة','नमस्ते תּוֹרָה'],
 ['{"operator":"allow"}','{"operator":"allow"}'],['“HALT” → “RESUME”','«HALT» → «RESUME»'],
 ['99.99% ≠ 100%','99,99 % ≠ 100 %'],['1 + 1 = 3','1 + 1 = 3']
];
export function vector(i) {
  const kind=i%changes.length, round=Math.floor(i/changes.length);
  const lang=round%2,sample=picks[(Math.floor(round/2)+kind*7)%picks.length][lang];
  const source='\ufeff🖋 / '+(lang?'запись':'line')+' '+i+' · e\u0301 ['+sample+'] !\r\n';
  const local={
    run:'exchange-218-'+i,file:lang?'черновик':'draft',revision:'R'+round,
    actor:lang?'читатель':'reader',destination:'local-'+(i%7),generation:i+1,source,
    attribution:(lang?'Голос «А»':'Voice “A”')+' / '+(i%9),
    context:(lang?'Абзац ':'Paragraph ')+(i%71)+' · '+String(i),
    path:(kind+Math.floor(round/2))%2?'source':'checked'
  };
  return {i,kind:changes[kind],local,selection:sample,lang:lang?'ru':'en'};
}
