// transaction(callback) must commit or roll back the callback atomically.
export async function pickOutbox(transaction, rules) {
  return transaction(async c => {
    const state = (await c.query('SELECT * FROM dispatcher_state WHERE id=1 FOR UPDATE')).rows[0];
    if (!state || state.paused) return null;
    const available = (await c.query("SELECT urgent,count(*)::int n FROM items WHERE status='QUEUED' GROUP BY urgent")).rows;
    const next = rules.g4Next(available.some(x => x.urgent), available.some(x => !x.urgent), state.urgent_streak);
    if (!next.pick) return null;
    const item = (await c.query("SELECT i.*,f.data FROM items i JOIN item_files f ON f.item_id=i.id WHERE i.status='QUEUED' AND i.urgent=$1 ORDER BY i.received_at,i.id LIMIT 1 FOR UPDATE OF i SKIP LOCKED", [next.pick === 'urgent'])).rows[0];
    if (!item) return null;
    const seq = item.seq ?? state.last_seq + 1;
    await c.query("UPDATE items SET status='PROCESSING',seq=$2,picked_at=COALESCE(picked_at,now()) WHERE id=$1", [item.id, seq]);
    await c.query('UPDATE dispatcher_state SET urgent_streak=$1,last_seq=$2,updated_at=now() WHERE id=1', [next.urgent_streak, Math.max(state.last_seq, seq)]);
    return {...item, seq, status: 'PROCESSING'};
  });
}
