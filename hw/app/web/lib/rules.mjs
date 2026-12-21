// Pure business rules shared by the web and its tests.
export const LIMITS = Object.freeze({ BATCH_MIN: 1, BATCH_MAX: 30, FILE_MAX_BYTES: 5242880, URGENT_MAX: 5, URGENT_STREAK_MAX: 4, MAX_ATTEMPTS: 3, ATTEMPT_TIMEOUT_MS: 60000, PENDING_CAP: 200, RETRY_AFTER_MIN_S: 60, REASON_MIN: 10, SHORT_SIDE_MIN: 320, OK_RATE_RED_X10: 700, UPSTREAM_STALE_MS: 30000 });
const success = () => ({ok: true, code: null});
const failure = code => ({ok: false, code});
export function countAnswer(raw) {
  const counts = {car: 0, bus: 0, truck: 0};
  const threshold = Math.round(raw.conf_threshold * 10000);
  for (const box of raw.boxes) if (Object.hasOwn(counts, box.cls) && Math.round(box.conf * 10000) >= threshold) counts[box.cls]++;
  return counts;
}
const total = a => a.car + a.bus + a.truck;
export function r1(a) { const t = total(a); return t <= 15 ? 'OK' : t <= 30 ? 'WARN' : 'ALERT'; }
export function r2(a) { const t = total(a); return t >= 1 && (a.bus + a.truck) * 100 > 40 * t ? 'WARN' : null; }
export function r3(a) { return a.truck >= 8 ? 'ALERT' : null; }
export function r4(width, height) { return width == null || height == null || Math.min(width, height) < LIMITS.SHORT_SIDE_MIN ? 'INVALID' : null; }
export function g7Pick(statuses) { return ['INVALID', 'ALERT', 'WARN', 'OK'].find(s => statuses.includes(s)) ?? null; }
export function g1BatchSize(n) { return n < 1 ? failure('G1_EMPTY') : n > 30 ? failure('G1_TOO_MANY') : success(); }
export function g2Item(name, bytes, magicHex) {
  const extension = /\.(?:jpe?g|png)$/i.test(name);
  const magic = typeof magicHex === 'string' && (/^ffd8ff/i.test(magicHex) || /^89504e470d0a1a0a/i.test(magicHex));
  return !extension || !magic ? failure('G2_TYPE') : bytes > LIMITS.FILE_MAX_BYTES ? failure('G2_SIZE') : success();
}
export function g3Urgent(n, urgent) { return urgent && n > 5 ? failure('G3_URGENT_LIMIT') : success(); }
export function g4Next(urgentWaiting, normalWaiting, streak) {
  if (urgentWaiting && (!normalWaiting || streak < 4)) return {pick: 'urgent', urgent_streak: streak + 1};
  if (normalWaiting) return {pick: 'normal', urgent_streak: 0};
  return {pick: null, urgent_streak: streak};
}
export function g5AfterAttempt(attempt, ok) { return ok ? 'SUCCESS' : attempt < 3 ? 'RETRY' : 'ERROR'; }
export function g6Check(pending, n, urgent) {
  if (urgent || pending + n <= 200) return {ok: true, http: 201, retry_after: null};
  return {ok: false, http: 429, retry_after: Math.max(60, Math.ceil((pending + n - 200) / 8) * 60)};
}
export function codePointLength(s) { return Array.from(s.trim()).length; }
export function g8Reason(reason, role) { return role !== 'reviewer' ? failure('G8_FORBIDDEN') : codePointLength(reason) < 10 ? failure('G8_REASON_SHORT') : success(); }
export function g9OkRate(ok, warn, alert) {
  const d = ok + warn + alert;
  if (!d) return {x10: null, text: 'NA'};
  const x10 = Math.floor((ok * 2000 + d) / (2 * d));
  return {x10, text: `${Math.floor(x10 / 10)}.${x10 % 10}`};
}
export function g10Alert(x10) { return x10 != null && x10 < 700 ? 'red' : 'none'; }
const columns = ['date','unit','total','ok','warn','alert','invalid','error','ok_rate'];
export function g11Header() { return columns.join(','); }
export function g11Row(row) { return columns.map(k => { const s = String(row[k] ?? ''); return /[",\r\n]/.test(s) ? `"${s.replaceAll('"', '""')}"` : s; }).join(','); }
export function g12Can(role, action) {
  return ({staff: ['submit','view_results'], reviewer: ['view_results','view_all_units','override','view_report'], admin: ['view_telemetry']}[role] ?? []).includes(action);
}
export function bangkokDate(isoUtc) { return new Date(new Date(isoUtc).getTime() + 7 * 3600000).toISOString().slice(0, 10); }
export function attemptUpstreamOutcomes(xUpstream, httpStatus) {
  if (!xUpstream || xUpstream.trim() === '-') return [];
  const addresses = xUpstream.split(/\s*,\s*|\s+:\s+/).map(s => s.trim()).filter(s => s && s !== '-');
  return addresses.map((upstream, i) => ({upstream, ok: i === addresses.length - 1 && httpStatus === 200}));
}
export function upstreamStates(nowMs, upstreams) {
  const recent = u => u.last_ok_ms != null && nowMs - u.last_ok_ms <= LIMITS.UPSTREAM_STALE_MS;
  return Object.fromEntries(upstreams.map((u, i) => [u.upstream, u.last_attempt_ok === false || (!recent(u) && upstreams.some((v, j) => j !== i && recent(v))) ? 'down' : 'up']));
}
export function makeRules(overrides = {}) {
  const rules = {countAnswer, r1, r2, r3, r4, g7Pick, g1BatchSize, g2Item, g3Urgent, g4Next, g5AfterAttempt, g6Check, codePointLength, g8Reason, g9OkRate, g10Alert, g11Header, g11Row, g12Can, bangkokDate, attemptUpstreamOutcomes, upstreamStates, ...overrides};
  rules.statusFromCounts = a => rules.g7Pick([rules.r1(a), rules.r2(a), rules.r3(a)]);
  rules.decideStatus = (a, width, height) => rules.g7Pick([rules.r1(a), rules.r2(a), rules.r3(a), rules.r4(width, height)]);
  rules.g4Sequence = (queue, initialStreak) => {
    const urgent = queue.filter(x => x.urgent), normal = queue.filter(x => !x.urgent), result = [];
    let streak = initialStreak;
    while (urgent.length || normal.length) {
      const next = rules.g4Next(urgent.length > 0, normal.length > 0, streak);
      streak = next.urgent_streak;
      result.push((next.pick === 'urgent' ? urgent : normal).shift().id);
    }
    return result;
  };
  return rules;
}
export const RULES = makeRules();
export const statusFromCounts = RULES.statusFromCounts;
export const decideStatus = RULES.decideStatus;
export const g4Sequence = RULES.g4Sequence;
