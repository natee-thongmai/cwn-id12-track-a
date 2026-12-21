import { makeRules } from './rules.mjs';
const overrides = process.env.BUG_MODE === '1' ? (await import('./bug-rules.mjs')).BUG_OVERRIDES : {};
export const rules = makeRules(overrides);
