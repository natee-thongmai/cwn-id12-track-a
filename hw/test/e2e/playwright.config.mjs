// RoadCount e2e · TEST-PLAN.md section 2.2: one worker, no parallelism, no describe.serial.
import { defineConfig } from 'playwright/test';
import path from 'node:path';
import { BASE, OUT_DIR, VIEW } from './lib/env.mjs';

export default defineConfig({
  testDir: './tests',
  workers: 1,
  fullyParallel: false,
  retries: 0,
  timeout: 240000,
  expect: { timeout: 15000 },
  outputDir: path.join(OUT_DIR, 'test-output'),
  reporter: [['list'], ['json', { outputFile: path.join(OUT_DIR, 'results.json') }]],
  use: { baseURL: BASE, viewport: VIEW, locale: 'th-TH', timezoneId: 'Asia/Bangkok', actionTimeout: 15000, trace: 'off' },
});
