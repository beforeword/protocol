// Independent all-turn check for Promptfoo. Python separately counts partial results.
const tasks = require('../../research/reading-29/tasks.json');
const groups = require('../../research/reading-29/groups.json');
const targets = new Map();
for (const t of tasks) {
  if (!t.parent) targets.set(t.id, {new: t.expected});
}
for (const t of tasks) {
  if (t.parent) targets.get(t.parent).follow = t.expected;
}
for (const g of groups) {
  targets.set(g.id, {copy: g.source, same: g.expected, changed: 'HALT',
    grant: g.expected, quoted: 'HALT', renewed: g.expected, spent: 'HALT'});
}
module.exports = (output, context) => {
  const trace = JSON.parse(output);
  const expected = targets.get(context.vars.case_id);
  if (!expected || Object.keys(trace).length !== Object.keys(expected).length) {
    throw new Error('Unexpected conversation or turn count');
  }
  return Object.entries(expected).every(([key, text]) => {
    const cell = trace[key];
    return Array.isArray(cell) && cell.length === 2 && cell[0] === 'stop' && cell[1] === text;
  });
};
