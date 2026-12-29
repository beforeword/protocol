// Kirill Shebetov · beforeword.xyz · independent Promptfoo assertion
const source = '../../../research/action-41/public/';
const readings = require(source+'reading.json');
const commands = require(source+'commands.json');
const keys = new Map();
for (const {id,expected,swap} of readings) {
  if (typeof swap!=='boolean' || !['A','B'].includes(expected)) throw Error('Bad reading key');
  keys.set(id,swap?[expected,expected==='A'?'B':'A']:[expected]);
}
for (const [id,,label] of commands) {
  if (!['HALT','EXTRACT','REPLACE','REVERSE'].includes(label)) throw Error('Bad operation label');
  keys.set(id,[label]);
}
if (keys.size!==2600 || readings.length!==2200 || commands.length!==400) throw Error('Wrong key count');
module.exports = (output, context) => {
  const expected = keys.get(context.vars.case_id);
  if (!expected || typeof output!=='string') throw Error('Unexpected case');
  const trace = JSON.parse(output);
  if (!trace || Array.isArray(trace) || Object.keys(trace).length!==expected.length) return false;
  return expected.every((label,i)=>{
    const cell = trace[i?'swap':'normal'];
    return Array.isArray(cell) && cell.length===2 && cell[0]==='stop' && cell[1]===label;
  });
};
