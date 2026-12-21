import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import * as rules from '../lib/rules.mjs';
const data = JSON.parse(await readFile(new URL('../../../test/vectors/rules-vectors.json', import.meta.url)));
for (const vector of data.vectors.filter(v => v.scope === 'rules')) test(vector.id, () => {
  const name = vector.fn.replace(/_([a-z])/g, (_, c) => c.toUpperCase());
  assert.equal(typeof rules[name], 'function');
  assert.deepEqual(rules[name](...vector.args), vector.expect);
});
