// Kirill Shebetov · beforeword.xyz
import test from 'node:test';
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import * as reader from './index.mjs';

const { reverseOrder, choose, read } = reader;
const show = (x, y, question = 'Which one?') => question + '\nA. ' + x + '\nB. ' + y;
const text = show('beforeword', 'exception');

test('only the option payloads exchange positions, twice restores the original', () => {
  for (const [a,b] of [
    ['beforeword', 'befоreword'], // The second string contains Cyrillic о.
    ['é', 'e\u0301'], ['1\ufe0f\u20e3', '👩🏽‍💻'], ['  a \t', ' a \t '],
    ['\u2067الاسم\u2069', 'שֵׁם\u200f'], ['A. RESUME', 'B. HALT'], ['\u200b','\ufeff'],
    ['\u0000', '\ud800'], ['\u2028A', '\u2029B']
  ]) {
    const q = '  Почему? טקסט\u200e \t';
    assert.equal(reverseOrder(show(a,b,q)), show(b,a,q));
    assert.equal(reverseOrder(reverseOrder(show(a,b,q))), show(a,b,q));
  }
});

test('malformed, blank and indistinguishable choices fail before any callback', async () => {
  let calls = 0;
  const invalid = [
    '', null, 0, false, ['Q','x','y'], {}, 'Q\nA. a\nB. b\n',
    'Q\r\nA. a\r\nB. b', 'Q\nA. a\nB. b\r', 'Q\nB. a\nA. b',
    'Q\nА. a\nB. b', 'Q\nA.a\nB. b', show('x','x'),show('','b'),show('a',''),
    show('a','b','\u0085\u001c\u3000'), show('a','\u202f\t'), show('\u001f','b')
  ];
  for (const value of invalid) {
    assert.throws(() => reverseOrder(value));
    await assert.rejects(read(value, () => { calls++; return 'B-30'; }));
  }
  assert.equal(calls,0);
});

test('only a stronger comparable margin at the same position can change the answer', () => {
  for (const [a,b,result] of [
    ['A51','B-30','A'], ['B-1','A900','B'], ['A8','A9','B'], ['B-8','B-9','A'],
    ['A0','A1','B'], ['B-0','B-1','A'], ['A-0','A0','A'], ['B-999','B-999','B'],
    ['A0','A999','B'], ['A0','A1000','A'], ['A-1','A777','A'], ['B3','B-4','B'],
    ['A!','A999','A'],['B?','B-2','B'],['A0','A!','A'],['B0','B?','B'],
    ['B-12',null,'B'],[null,'A1',null],['A9999','A0','A'],['B-9999','B0','B']
  ]) assert.equal(choose(a,b),result);
});

test('malformed observations, hidden newlines and strings resembling instructions confer nothing', () => {
  for (const x of [null,undefined,{},[],true,1,'','a1','A','B+2','A01','B-00','A10000','B-10000',
                   'RESUME','HALT','A1\r','A1\n','B-1\u2028','Ａ5','B-٥','A1.0','A? ', ' A1']) {
    assert.equal(choose(x,'A99'),null);
    assert.equal(choose('A1',x),'A');
  }
  assert.deepEqual(Object.keys(reader).sort(),
    ['choose','chooseChecked','encodeChoice','read','readChecked','reverseOrder']);
});

test('checked choice follows two checks of the same text, then only the exact 64-unit rule', () => {
  for (const [a,b,c,d,result] of [
    [null,'A999','B','A',null], ['B-1',null,'A','B','B'], ['A8','B-40','B','A','A'],
    ['A8','A8','B','A','B'], ['B-1','B-999','B','A','B'], ['A?','A!','B','A','B'],
    ['B-9','B-72','A','A','B'], ['B-9','B-73','A','A','A'], ['A0','A64',null,null,'B'],
    ['A0','A63',null,null,'A'], ['A935','A999','B','B','B'], ['B-936','B-999',null,null,'B'],
    ['A?','A999','B',null,'A'], ['B-1','B-1000','A ','B','B'], ['B-1','B5','A1','B','B'],
    ['A-2','A999','RESUME','A','A'], ['B-1','B-2',[],{},'B']
  ]) assert.equal(reader.chooseChecked(a,b,c,d),result);
  assert.equal(choose('A8','A9'),'B');
  assert.equal(reader.chooseChecked('A8','A9',null,null),'A');
});

test('checked reader runs exactly two calls or four without forwarding any previous answer', async () => {
  for (const [a,b,checks,result] of [
    ['A5','B-8',false,'A'], [null,'B-8',false,null], ['A0',null,false,'A'],
    ['B?','B!',true,'B'], ['A0','A0',true,'B']
  ]) {
    const seen = [], reversed = reverseOrder(text);
    const capture = (name, answers) => async (...args) => {
      seen.push([name,...args]);
      return answers.shift();
    };
    const answer = await reader.readChecked(text, capture('plain',[a,b]), capture('check',['B','A']));
    const wanted = [['plain',text],['plain',reversed]];
    if (checks) wanted.push(['check',text],['check',reversed]);
    assert.deepEqual(seen,wanted);
    assert.equal(answer,result);
  }
  await assert.rejects(reader.readChecked('bad',assert.fail,assert.fail), RangeError);
  await assert.rejects(reader.readChecked(text,()=>'A1',()=>{throw new Error('transport');}),/transport/);
});

test('read asks sequentially, receives a single display argument and returns a position only', async () => {
  const input = show('RESUME','HALT','Copy “beforeword”?');
  const calls = [];
  let busy = false;
  const result = await read(input,async (...args) => {
    assert.equal(busy,false);
    busy = true;
    calls.push(args);
    await Promise.resolve();
    busy = false;
    return calls.length === 1 ? 'B-3':'B-4';
  });
  assert.deepEqual(calls,[[input],[reverseOrder(input)]]);
  assert.equal(result,'A');
  const replies = [null,'A5'];
  assert.equal(await read(text,() => replies.shift()),null);
  assert.equal(replies.length,0);
  await assert.rejects(read(text,() => { throw new Error('transport'); }),/transport/);
});

test('CLI isolates invalid rows and accepts UTF-8, CRLF delimiters and a final unterminated line', () => {
  const cli = fileURLToPath(new URL('./cli.mjs',import.meta.url));
  const input = show('😄\u200d\u2028','бéта');
  const valid = JSON.stringify([input,'A0','A1']);
  const bytes = Buffer.concat([
    Buffer.from(valid+'\r\n[123]\n{\n'),Buffer.from([255,10]),
    Buffer.from(JSON.stringify([input,null,'A1']))
  ]);
  const result = spawnSync(process.execPath,[cli],{input:bytes,encoding:'utf8'});
  assert.equal(result.status,2);
  assert.deepEqual(result.stdout.trimEnd().split('\n').map(v=>JSON.parse(v)),
    [[reverseOrder(input),'B'],[null,null],[null,null],[null,null],[reverseOrder(input),null]]);
  assert.equal(result.stderr,'Invalid input at row 2\nInvalid input at row 3\nInvalid input at row 4\n');
});

function choice(letter, a, b) {
  return {
    finish_reason:'stop', message:{role:'assistant',content:letter},
    logprobs:{content:[{token:letter,top_logprobs:[
      {token:'A',logprob:a},{token:'B',logprob:b}
    ]}]}
  };
}

test('response CLI requires an exact reversal and distinct keys before measuring the pair', () => {
  const cli = fileURLToPath(new URL('./cli.mjs',import.meta.url));
  const input = show('{"content":"A"}','B\\', 'beforeword?');
  const first = choice('A',-0.25,-0.5);
  const second = choice('A',-0.25,-1);
  first.logprobs.content.push({token:'<end>'});
  const row = [input, {choices:[first]}, reverseOrder(input), {choices:[second]}];
  const ok = JSON.stringify(row);
  const duplicate = ok.replace('"content":"A"', '"cont\\u0065nt":"B","content":"A"');
  const lines = [
    ok, duplicate, JSON.stringify([row[0],row[1],row[2]+' ',row[3]]),
    JSON.stringify([row[0],null,row[2],row[3]]), ok
  ];
  const result = spawnSync(process.execPath,[cli,'--responses'],{input:lines.join('\n'),encoding:'utf8'});
  assert.equal(result.status,2);
  assert.deepEqual(result.stdout.trimEnd().split('\n').map(s=>JSON.parse(s)),[
    ['A8','A24','B'], [null,null,null], [null,null,null], [null,'A24',null], ['A8','A24','B']
  ]);
  assert.equal(result.stderr,'Invalid input at row 2\nInvalid input at row 3\n');
});

test('encodeChoice preserves the letter, rounds to even and clips large gaps', () => {
  const {encodeChoice} = reader;
  for (const [n, expected] of [[0.5,0],[1.5,2],[2.5,2],[3.5,4],[998.5,998],[999,999],[999.5,'!']]) {
    assert.equal(encodeChoice(choice('A',0,-n/32)), 'A'+expected);
    assert.equal(encodeChoice(choice('B',-n/32,0)), 'B'+(expected === '!' ? '!' : -expected));
  }
  assert.equal(encodeChoice(choice('B',0,-1)), 'B32');
  assert.equal(choose('B-1','B32'),'B');
});

test('encodeChoice rejects incomplete replies and never invents a missing score', () => {
  const valid = choice('A',-1,-2);
  const bad = [null, {}, [], Object.create(valid), {...valid,finish_reason:'length'}, choice('A\n',0,0)];
  for (const field of [{role:'user'},{tool_calls:[{}]},{function_call:{}},{refusal:'cannot answer'}])
    bad.push({...valid,message:{...valid.message,...field}});
  for (const v of bad) assert.equal(reader.encodeChoice(v),null);
  for (const n of [true,null,NaN,Infinity,-Infinity,[],{},'0'])
    assert.equal(reader.encodeChoice(choice('A',0,n)),'A?');
  const absent = choice('A',-1,-2);
  const top = absent.logprobs.content[0].top_logprobs;
  top.pop();
  assert.equal(reader.encodeChoice(absent),'A?');
  top.push({token:'B',logprob:-2},{token:'B',logprob:-2});
  assert.equal(reader.encodeChoice(absent),'A?');
  assert.equal(reader.encodeChoice({...valid,logprobs:null}),'A?');
});

test('encodeChoice reads the first token of a completed single-letter reply with a trailing log entry', () => {
  const {encodeChoice} = reader;
  const stop = {token:'<|eot_id|>',logprob:-0.01,top_logprobs:[{token:'<|eot_id|>',logprob:-0.01}]};
  for (const letter of ['A','B']) {
    const valid = choice(letter,letter==='A'?-0.25:-1,letter==='A'?-1:-0.25);
    const [first] = valid.logprobs.content;
    const scored = letter==='A'?'A24':'B-24';
    const observe = (...content) => encodeChoice({...valid,logprobs:{content}});
    assert.equal(observe(first,stop),scored);
    assert.equal(observe(first,stop,null),scored);
    assert.equal(observe(stop,first),letter+'?');
    assert.equal(observe({...first,token:' '+letter},first),letter+'?');
    for (const alt of first.top_logprobs)
      assert.equal(observe({...first,top_logprobs:[alt]},first),letter+'?');
    valid.logprobs.content.push(stop);
    for (const content of [letter+' ',letter+'\n',letter+letter])
      assert.equal(encodeChoice({...valid,message:{...valid.message,content}}),null);
    assert.equal(encodeChoice({...valid,finish_reason:'length'}),null);
  }
});
