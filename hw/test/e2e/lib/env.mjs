// Shared settings for the RoadCount e2e suite (TEST-PLAN.md section 2).
import path from 'node:path';
import fs from 'node:fs';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

export const E2E_DIR = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
export const REPO = path.resolve(E2E_DIR, '../../..');
export const BASE = process.env.BASE_URL || 'http://127.0.0.1:3430';
export const TEST_KEY = process.env.TEST_KEY || 'hw-test-key';
export const PASSWORD = process.env.SEED_PASSWORD || 'Hw-test-pass';
// Folder that holds docker-compose.yml of the running stack (the clean clone by default).
export const APP_DIR = path.resolve(process.env.APP_DIR || path.join(REPO, 'hw/app'));
export const PROJECT = process.env.COMPOSE_PROJECT || path.basename(APP_DIR);
export const ROUND = process.env.ROUND || 'A';
export const OUT_DIR = path.resolve(process.env.OUT_DIR || path.join(REPO, '.local/e2e-out', ROUND));
export const VIDEO_DIR = path.join(OUT_DIR, 'videos');
export const FIXTURES = path.resolve(process.env.FIXTURE_DIR || path.join(REPO, '.local/e2e-fixtures'));
export const VIEW = { width: 960, height: 600 };
export const FINAL = ['OK', 'WARN', 'ALERT', 'INVALID', 'ERROR'];
export const HOME = { staff1: '/submit', staff2: '/submit', reviewer1: '/results', admin1: '/telemetry' };

export function ensureFixtures() {
  if (!fs.existsSync(path.join(FIXTURES, 'manifest.json'))) {
    execFileSync('python3', [path.join(E2E_DIR, 'make_fixtures.py'), FIXTURES], { stdio: 'inherit' });
  }
}

const cache = new Map();
export function fixture(kind) {
  if (!cache.has(kind)) cache.set(kind, fs.readFileSync(path.join(FIXTURES, kind)));
  return cache.get(kind);
}

const MIME = { '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.png': 'image/png', '.gif': 'image/gif', '.txt': 'text/plain' };
// A file to upload: `name` is what the web and mock see, `kind` picks the bytes from the fixture folder.
export function file(name, kind = 'jpg_640x640.jpg') {
  return { name, mimeType: MIME[path.extname(name).toLowerCase()] || 'application/octet-stream', buffer: fixture(kind) };
}
export const files = (names, kind) => names.map(n => file(n, kind));
export const seqNames = (prefix, from, to, ext = '.jpg') =>
  Array.from({ length: to - from + 1 }, (_, i) => `${prefix}${String(from + i).padStart(2, '0')}${ext}`);

export function sh(cmd, args, opts = {}) {
  return execFileSync(cmd, args, { encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'], ...opts });
}
export function compose(...args) {
  return sh('docker', ['compose', '-p', PROJECT, ...args], { cwd: APP_DIR });
}
export function psql(sql) {
  return sh('docker', ['compose', '-p', PROJECT, 'exec', '-T', 'db', 'psql', '-U', 'roadcount', '-d', 'roadcount', '-At', '-c', sql], { cwd: APP_DIR }).trim();
}
export function nginxLog() {
  const p = path.join(APP_DIR, 'logs/nginx_access.log');
  return fs.existsSync(p) ? fs.readFileSync(p, 'utf8') : '';
}
export const sleep = ms => new Promise(r => setTimeout(r, ms));
