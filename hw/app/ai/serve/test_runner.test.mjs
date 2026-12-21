import { test } from 'node:test';
import { strict as assert } from 'node:assert';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { dirname } from 'node:path';

test('CPU serve unit tests and import', () => {
  const run = spawnSync('python3', ['-B', 'test_serve.py'], { cwd: dirname(fileURLToPath(import.meta.url)), encoding: 'utf8' });
  assert.equal(run.status, 0, run.stderr || run.error?.message);
});
