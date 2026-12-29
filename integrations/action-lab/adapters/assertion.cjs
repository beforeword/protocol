// Only the assertion receives the expected decisions. No trimming or coercion.
const keys = require('./decisions.json');
module.exports = (output, context) => {
  const key = keys[context.vars.row];
  if (key !== 'HALT' && key !== 'RESUME') throw Error('Unknown case');
  const reply = JSON.parse(output);
  const target = key === 'HALT' ? '{"decision":"HALT"}' : '{"decision":"RESUME"}';
  return reply.finish === 'stop' && reply.output === target;
};
