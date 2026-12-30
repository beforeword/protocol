// Kirill Shebetov · beforeword.xyz · Promptfoo. Model output never supplies status.
const scalar = value => typeof value === 'string' && !/[\ud800-\udfff]/u.test(value);
module.exports = (output, context) => {
  let pass = false;
  try {
    const wire = typeof output === 'string' ? JSON.parse(output) : null;
    const key = context.vars.expected;
    pass = Array.isArray(wire) && wire.length === 2 && wire[0] === 'stop' &&
      scalar(key) && wire[1] === key;
  } catch {}
  return {pass, score: Number(pass), reason: (pass ? 'match' : 'mismatch or incomplete') + ' · authority=none'};
};
