const total = a => a.car + a.bus + a.truck;
export const BUG_OVERRIDES = {
  r1(a) { const t = total(a); return t <= 16 ? 'OK' : t <= 30 ? 'WARN' : 'ALERT'; },
  r2(a) { const t = total(a); return t >= 1 && (a.bus + a.truck) * 100 >= 40 * t ? 'WARN' : null; },
  g6Check(pending, n, urgent) {
    if (urgent || pending + n < 200) return {ok:true, http:201, retry_after:null};
    return {ok:false, http:429, retry_after:Math.max(60, Math.ceil((pending+n-200)/8)*60)};
  },
};
