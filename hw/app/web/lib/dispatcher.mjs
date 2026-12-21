// Dependencies are injected so dispatch can be verified without PostgreSQL or a model.
export async function dispatchItem({item, query, transaction, send, rules, backoffMs = 200, sleep = ms => new Promise(r => setTimeout(r, ms))}) {
  for (;;) {
    const updated = (await query("UPDATE items SET attempts=attempts+1 WHERE id=$1 AND status='PROCESSING' AND attempts<3 RETURNING attempts", [item.id])).rows[0];
    if (!updated) return;
    const n = updated.attempts, started = new Date();
    let result;
    try { result = await send(item, n); } catch (e) { result = {ok:false, http_status:0, error:e.name === 'TimeoutError' ? 'timeout' : 'connect'}; }
    const {ok = false, http_status = 0, request_id = null, x_upstream = null, raw = null, error = null} = result;
    const outcome = rules.g5AfterAttempt(n, ok);
    const recorded = await transaction(async c => {
      const exists = (await c.query("SELECT id FROM items WHERE id=$1 AND status='PROCESSING' FOR UPDATE", [item.id])).rowCount;
      if (!exists) return false;
      await c.query('INSERT INTO attempts(item_id,attempt_no,t_send,t_recv,http_status,request_id,x_upstream,ok,error) VALUES($1,$2,$3,now(),$4,$5,$6,$7,$8)', [item.id,n,started,http_status,request_id,x_upstream,ok,error]);
      if (outcome !== 'RETRY') {
        const answer = ok ? rules.countAnswer(raw) : null;
        const status = ok ? rules.decideStatus(answer,item.width,item.height) : 'ERROR';
        await c.query("UPDATE items SET status=$2,original_status=$2,raw=$3,answer=$4,request_id=$5,upstream=$6,error=$7,finished_at=now(),updated_at=now() WHERE id=$1 AND status='PROCESSING'", [item.id,status,ok ? JSON.stringify(raw) : null,answer ? JSON.stringify(answer) : null,request_id,x_upstream,error]);
      }
      return true;
    });
    if (!recorded || outcome !== 'RETRY') return outcome;
    await sleep(backoffMs);
  }
}
