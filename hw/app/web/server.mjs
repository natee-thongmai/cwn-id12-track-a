import http from 'node:http';
import { createHmac, randomBytes, scryptSync, timingSafeEqual } from 'node:crypto';
import { readFile } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';

// Dependencies and schema are supplied by the web and database blocks.
const { rules } = await import('./lib/active-rules.mjs');
const { pickOutbox } = await import('./lib/outbox.mjs');
const { dispatchItem } = await import('./lib/dispatcher.mjs');
const { default: pg } = await import('pg');
const { default: Busboy } = await import('busboy');
const pool = new pg.Pool({ connectionString: process.env.DATABASE_URL });
const secret = process.env.SESSION_SECRET;
if (!secret || !process.env.SEED_PASSWORD) throw new Error('SESSION_SECRET and SEED_PASSWORD are required');
const schema = await readFile(new URL('./db/schema.sql', import.meta.url), 'utf8');
await pool.query(schema);
await pool.query("INSERT INTO dispatcher_state(id) VALUES(1) ON CONFLICT (id) DO NOTHING");
for (const [username, role, unit] of [['staff1','staff','U1'],['staff2','staff','U2'],['reviewer1','reviewer',null],['admin1','admin',null]]) {
  const salt = randomBytes(16).toString('base64');
  const hash = `scrypt$${salt}$${scryptSync(process.env.SEED_PASSWORD, salt, 64).toString('base64')}`;
  await pool.query('INSERT INTO users(username,password_hash,role,unit) VALUES($1,$2,$3,$4) ON CONFLICT(username) DO NOTHING', [username,hash,role,unit]);
}
await pool.query("UPDATE items SET status='QUEUED' WHERE status='PROCESSING' AND attempts<3");
await pool.query("UPDATE items SET status='ERROR',original_status='ERROR',error='interrupted',finished_at=now() WHERE status='PROCESSING' AND attempts>=3");
const homes = { staff:'/submit', reviewer:'/results', admin:'/telemetry' };
const sign = data => createHmac('sha256', secret).update(data).digest('base64url');
function session(req) {
  try {
    const cookie = (req.headers.cookie || '').split(';').map(x => x.trim()).find(x => x.startsWith('rc_session='));
    const [data, mac] = decodeURIComponent(cookie.slice(11)).split('.');
    const expected = Buffer.from(sign(data)), got = Buffer.from(mac);
    if (got.length !== expected.length || !timingSafeEqual(got,expected)) return null;
    const value = JSON.parse(Buffer.from(data,'base64url').toString());
    return Date.now() - value.iat < 43200000 && value.iat <= Date.now() ? value : null;
  } catch { return null; }
}
const send = (res, status, data, headers={}) => { res.writeHead(status, {'Content-Type':'application/json; charset=utf-8', ...headers}); res.end(JSON.stringify(data)); };
const error = (res,status,code,message=code,extra={}) => send(res,status,{error:code,message,...extra});
async function json(req) { let s=''; for await (const chunk of req) { s+=chunk; if (s.length>65536) throw Error('body too large'); } return JSON.parse(s || '{}'); }
async function multipart(req) {
  return new Promise((resolve,reject) => {
    let parser; try { parser=Busboy({headers:req.headers, limits:{files:31,fileSize:5242881,fields:32}}); } catch(e) { reject(e); return; }
    const files=[], fields={}; let tooMany=false;
    parser.on('field',(name,value)=>{fields[name]=value;});
    parser.on('file',(name,stream,info)=>{ if(name!=='files'){stream.resume();return;} const chunks=[]; let size=0; stream.on('data',c=>{size+=c.length;chunks.push(c);}); stream.on('end',()=>files.push({name:info.filename, mime:info.mimeType, size, data:Buffer.concat(chunks)})); });
    parser.on('filesLimit',()=>{tooMany=true;}); parser.on('error',reject); parser.on('close',()=>resolve({files,fields,tooMany})); req.pipe(parser);
  });
}
function dimensions(b) {
  if (b.length>=24 && b.subarray(0,8).equals(Buffer.from('89504e470d0a1a0a','hex'))) return [b.readUInt32BE(16),b.readUInt32BE(20)];
  if (b.length<4 || b[0]!==255 || b[1]!==216) return [null,null];
  let i=2; while(i+4<b.length) { if(b[i++]!==255) continue; let marker=b[i++]; while(marker===255 && i<b.length) marker=b[i++]; if(marker===216 || marker===217 || marker===1 || (marker>=208 && marker<=215)) continue; if(i+2>b.length) break; const len=b.readUInt16BE(i); if(len<2 || i+len>b.length) break; if([192,193,194,195,197,198,199,201,202,203,205,206,207].includes(marker) && len>=7) return [b.readUInt16BE(i+5),b.readUInt16BE(i+3)]; i+=len; } return [null,null];
}
const itemSelect = `SELECT i.id,i.item_label AS item,i.unit,i.urgent,i.status,i.original_status,i.seq,i.attempts,i.upstream,i.request_id,i.received_at,i.finished_at,i.width,i.height,i.answer,i.error, CASE WHEN o.id IS NULL THEN NULL ELSE json_build_object('old_status',o.old_status,'new_status',o.new_status,'reason',o.reason,'by',u.username,'at',o.at) END AS override FROM items i LEFT JOIN LATERAL (SELECT * FROM overrides WHERE item_id=i.id ORDER BY id DESC LIMIT 1) o ON true LEFT JOIN users u ON u.id=o.by_user_id`;
const normalize = row => ({...row,id:Number(row.id)});
async function transaction(fn) { const c=await pool.connect(); try { await c.query('BEGIN'); const result=await fn(c); await c.query('COMMIT'); return result; } catch(e) { await c.query('ROLLBACK'); throw e; } finally { c.release(); } }
async function build() { let commit=(process.env.GIT_COMMIT || 'unknown').slice(0,7); try { const head=(await readFile('/repo-git/HEAD','utf8')).trim(); commit=(head.startsWith('ref: ') ? (await readFile('/repo-git/'+head.slice(5),'utf8')).trim() : head).slice(0,7); } catch {} return {tag:process.env.STUDENT_TAG || 'hw-12a-xxxxxx',mode:process.env.AI_MODE || 'mock',commit,utc:new Date().toISOString(),instance:process.env.VAST_INSTANCE_ID || ''}; }
async function report(date) {
  const result=await pool.query(`SELECT unit,status,count(*)::int AS n FROM items WHERE (received_at AT TIME ZONE 'Asia/Bangkok')::date=$1::date AND status IN ('OK','WARN','ALERT','INVALID','ERROR') GROUP BY unit,status`,[date]);
  return ['U1','U2'].map(unit=>{ const row={unit,total:0,ok:0,warn:0,alert:0,invalid:0,error:0}; for(const x of result.rows.filter(x=>x.unit===unit)){row[x.status.toLowerCase()]=x.n;row.total+=x.n;} const rate=rules.g9OkRate(row.ok,row.warn,row.alert); return {...row,ok_rate:rate.text,alert_flag:rules.g10Alert(rate.x10)}; });
}
async function telemetry() {
 const pending=Number((await pool.query("SELECT count(*) FROM items WHERE NOT urgent AND status IN ('QUEUED','PROCESSING')")).rows[0].count);
 const dispatcher=(await pool.query('SELECT paused,urgent_streak,last_seq FROM dispatcher_state WHERE id=1')).rows[0];
 const attempts=(await pool.query('SELECT x_upstream,http_status,t_recv FROM attempts ORDER BY t_recv,id')).rows;
 const upstreams=(process.env.AI_UPSTREAMS || '127.0.0.1:8101,127.0.0.1:8201').split(',').map(upstream=>({upstream:upstream.trim(),count:0,last_ok_at:null,last_status:null,last_attempt_ok:null,last_ok_ms:null}));
 for(const a of attempts) for(const o of rules.attemptUpstreamOutcomes(a.x_upstream,a.http_status)) { const u=upstreams.find(x=>x.upstream===o.upstream); if(u){u.count++;u.last_attempt_ok=o.ok;u.last_status=o.ok ? 200 : a.http_status;if(o.ok){u.last_ok_at=a.t_recv;u.last_ok_ms=+new Date(a.t_recv);}} }
 const states=rules.upstreamStates(Date.now(),upstreams); return {pending,dispatcher,upstreams:upstreams.map(({last_attempt_ok,last_ok_ms,...u})=>({...u,state:states[u.upstream]}))};
}
async function api(req,res,url) {
 const path=url.pathname, method=req.method, user=session(req);
 if(path==='/api/health' && method==='GET') { try { await pool.query('SELECT 1'); return send(res,200,{status:'ok'}); } catch { return send(res,503,{status:'starting'}); } }
 if(path==='/api/build' && method==='GET') return send(res,200,await build());
 if(path==='/api/login' && method==='POST') { const body=await json(req); const row=(await pool.query('SELECT * FROM users WHERE username=$1',[body.username])).rows[0]; let valid=false; if(row && typeof body.password==='string'){const [,salt,hash]=row.password_hash.split('$'); const got=scryptSync(body.password,salt,64), expected=Buffer.from(hash,'base64');valid=got.length===expected.length && timingSafeEqual(got,expected);} if(!valid) return error(res,401,'BAD_CREDENTIALS','ชื่อผู้ใช้หรือรหัสผ่านไม่ถูกต้อง'); const payload={uid:row.id,username:row.username,role:row.role,unit:row.unit,iat:Date.now()}, data=Buffer.from(JSON.stringify(payload)).toString('base64url'); return send(res,200,{user:{username:row.username,role:row.role,unit:row.unit},home:homes[row.role]},{'Set-Cookie':`rc_session=${data}.${sign(data)}; HttpOnly; SameSite=Lax; Path=/; Max-Age=43200`}); }
 if(path==='/api/logout' && method==='POST') return send(res,200,{ok:true},{'Set-Cookie':'rc_session=; HttpOnly; SameSite=Lax; Path=/; Max-Age=0'});
 if(path.startsWith('/api/test/')) { if(process.env.ENABLE_TEST_API!=='1') return error(res,404,'TEST_API_DISABLED'); if(!process.env.TEST_KEY || req.headers['x-test-key']!==process.env.TEST_KEY) return error(res,403,'BAD_TEST_KEY'); if(path==='/api/test/reset' && method==='POST'){await transaction(async c=>{await c.query('SELECT id FROM dispatcher_state WHERE id=1 FOR UPDATE');await c.query('TRUNCATE overrides,attempts,item_files,items,batches');await c.query('UPDATE dispatcher_state SET paused=false,urgent_streak=0,last_seq=0 WHERE id=1');});return send(res,200,{ok:true});} if(path==='/api/test/dispatcher' && method==='POST'){const b=await json(req);if(typeof b.paused!=='boolean')return error(res,400,'BAD_REQUEST');await pool.query('UPDATE dispatcher_state SET paused=$1 WHERE id=1',[b.paused]);return send(res,200,{paused:b.paused});} return error(res,404,'NOT_FOUND'); }
 if(!user) return error(res,401,'UNAUTHENTICATED');
 if(path==='/api/me' && method==='GET') return send(res,200,{username:user.username,role:user.role,unit:user.unit});
 const allowed=action=>rules.g12Can(user.role,action);
 if(path==='/api/batches' && method==='POST') {
  if(!allowed('submit')) return error(res,403,'FORBIDDEN'); const form=await multipart(req), n=form.tooMany?31:form.files.length, urgent=['true','1','on'].includes(form.fields.urgent); let check=rules.g1BatchSize(n); if(check.ok) check=rules.g3Urgent(n,urgent); if(check.ok) for(const f of form.files){check=rules.g2Item(f.name,f.size,f.data.subarray(0,8).toString('hex'));if(!check.ok)break;} if(!check.ok)return error(res,400,check.code);
  const result=await transaction(async c=>{await c.query('SELECT pg_advisory_xact_lock(4206)');const p=Number((await c.query("SELECT count(*) FROM items WHERE NOT urgent AND status IN ('QUEUED','PROCESSING')")).rows[0].count); const cap=rules.g6Check(p,n,urgent); if(!cap.ok)return {cap}; const batch=(await c.query('INSERT INTO batches(user_id,unit,urgent,n_items) VALUES($1,$2,$3,$4) RETURNING id',[user.uid,user.unit,urgent,n])).rows[0];const items=[];for(const f of form.files){const [w,h]=dimensions(f.data);const row=(await c.query("INSERT INTO items(batch_id,unit,urgent,item_label,mime,bytes,width,height) VALUES($1,$2,$3,$4,$5,$6,$7,$8) RETURNING id,item_label AS item,status",[batch.id,user.unit,urgent,f.name,/\.png$/i.test(f.name)?'image/png':'image/jpeg',f.size,w,h])).rows[0];await c.query('INSERT INTO item_files(item_id,data) VALUES($1,$2)',[row.id,f.data]);items.push(normalize(row));}return {batch_id:Number(batch.id),accepted:n,items};}); if(result.cap)return send(res,429,{error:'G6_CAPACITY',message:'คิวงานปกติเต็ม',retry_after:result.cap.retry_after},{'Retry-After':String(result.cap.retry_after)});return send(res,201,result);
 }
 if(path==='/api/items' && method==='GET'){if(!allowed('view_results'))return error(res,403,'FORBIDDEN');const q=user.role==='staff' ? await pool.query(itemSelect+' WHERE i.unit=$1 ORDER BY i.id DESC',[user.unit]) : await pool.query(itemSelect+' ORDER BY i.id DESC');return send(res,200,{items:q.rows.map(normalize)});}
 const match=path.match(/^\/api\/items\/(\d+)\/override$/); if(match && method==='POST'){if(!allowed('override'))return error(res,403,'FORBIDDEN');const b=await json(req), valid=rules.g8Reason(typeof b.reason==='string'?b.reason:'',user.role);if(!valid.ok)return error(res,400,valid.code);if(!['OK','WARN','ALERT','INVALID'].includes(b.status))return error(res,400,'BAD_STATUS');const result=await transaction(async c=>{const x=(await c.query('SELECT status FROM items WHERE id=$1 FOR UPDATE',[match[1]])).rows[0];if(!x)return 'NOT_FOUND';if(!['OK','WARN','ALERT','INVALID','ERROR'].includes(x.status))return 'NOT_FINAL';await c.query('INSERT INTO overrides(item_id,old_status,new_status,reason,by_user_id) VALUES($1,$2,$3,$4,$5)',[match[1],x.status,b.status,b.reason.trim(),user.uid]);await c.query('UPDATE items SET status=$2,updated_at=now() WHERE id=$1',[match[1],b.status]);return normalize((await c.query(itemSelect+' WHERE i.id=$1',[match[1]])).rows[0]);});return typeof result==='string'?error(res,result==='NOT_FOUND'?404:400,result):send(res,200,{item:result});}
 if((path==='/api/report'||path==='/api/report.csv') && method==='GET'){if(!allowed('view_report'))return error(res,403,'FORBIDDEN'); const date=url.searchParams.get('date') || rules.bangkokDate(new Date().toISOString()); if(!/^\d{4}-\d{2}-\d{2}$/.test(date) || Number.isNaN(Date.parse(date+'T00:00:00Z')) || new Date(date+'T00:00:00Z').toISOString().slice(0,10)!==date)return error(res,400,'BAD_DATE');const rows=await report(date);if(path.endsWith('.csv')){res.writeHead(200,{'Content-Type':'text/csv; charset=utf-8','Content-Disposition':`attachment; filename="report-${date}.csv"`});return res.end([rules.g11Header(),...rows.map(x=>rules.g11Row({...x,date}))].join('\n')+'\n');}return send(res,200,{date,threshold:'70.0',rows});}
 if(path==='/api/telemetry' && method==='GET'){if(!allowed('view_telemetry'))return error(res,403,'FORBIDDEN');return send(res,200,await telemetry());} return error(res,404,'NOT_FOUND');
}
const delay=ms=>new Promise(resolve=>setTimeout(resolve,ms));
async function pick() { return pickOutbox(transaction, rules); }
async function dispatch(item) {
 return dispatchItem({item, query:(...args)=>pool.query(...args), transaction, rules,
  backoffMs:Number(process.env.RETRY_BACKOFF_MS || 200), send:async (entry,n)=>{
   const form=new FormData(); form.append('file',new Blob([entry.data],{type:entry.mime}),entry.item_label);
   const response=await fetch(new URL('/predict',process.env.AI_BASE_URL || 'http://nginx:8080'),{method:'POST',headers:{Authorization:`Bearer ${process.env.AI_API_KEY || ''}`,'X-Item-Id':String(entry.id),'X-Attempt':String(n)},body:form,signal:AbortSignal.timeout(Number(process.env.AI_TIMEOUT_MS || 60000))});
   const request_id=response.headers.get('x-request-id'), x_upstream=response.headers.get('x-upstream');
   let raw=null; if(response.ok) { try {raw=(await response.json()).raw;} catch {} }
   const ok=response.ok && !!raw && Array.isArray(raw.boxes) && typeof raw.conf_threshold==='number';
   return {ok,http_status:response.status,request_id,x_upstream,raw,error:ok?null:response.ok?'bad_response':`http_${response.status}`};
 }});
}
async function worker(){for(;;){try{const item=await pick();if(item)await dispatch(item);else await delay(Number(process.env.DISPATCH_POLL_MS || 100));}catch(e){console.error('dispatcher error:',e.message);await delay(1000);}}}
for(let i=0;i<Math.max(1,Number(process.env.DISPATCH_CONCURRENCY || 4));i++)void worker();
let handler=null;
if(process.env.NEXT_DISABLED!=='1'){const next=(await import('next')).default;const app=next({dev:process.env.NODE_ENV!=='production',dir:fileURLToPath(new URL('.',import.meta.url))});await app.prepare();handler=app.getRequestHandler();}
const server=http.createServer(async(req,res)=>{try {const url=new URL(req.url,'http://localhost');if(url.pathname.startsWith('/api/'))return await api(req,res,url);const user=session(req);if(url.pathname==='/'){res.writeHead(302,{Location:user?homes[user.role]:'/login'});return res.end();}const pages={'/submit':['staff'],'/results':['staff','reviewer'],'/report':['reviewer'],'/telemetry':['admin']};if(pages[url.pathname]){if(!user){res.writeHead(302,{Location:'/login'});return res.end();}if(!pages[url.pathname].includes(user.role)){const b=await build();res.writeHead(403,{'Content-Type':'text/html; charset=utf-8'});const safe=s=>String(s).replace(/[&<>"']/g,''); const tag=safe(b.tag),mode=safe(b.mode),commit=safe(b.commit),instance=safe(b.instance),utc=b.utc.slice(0,19)+'Z'; return res.end(`<!doctype html><html lang="th"><body><p data-testid="forbidden-message">ไม่มีสิทธิ์เข้าหน้านี้</p><footer data-testid="build-stamp" data-tag="${tag}" data-mode="${mode}" data-commit="${commit}" data-utc="${utc}" data-instance="${instance}">${tag} · ${mode} · ${commit} · ${utc}${mode==='gpu' && instance ? ` · vast:${instance}` : ''}</footer><script>setInterval(()=>{const f=document.querySelector('[data-testid="build-stamp"]');const d=f.dataset;d.utc=new Date(Date.parse(d.utc)+1000).toISOString().slice(0,19)+'Z';f.textContent=[d.tag,d.mode,d.commit,d.utc].join(' · ')+(d.mode==='gpu' && d.instance ? ' · vast:'+d.instance : '');},1000)</script></body></html>`);}}if(handler)return handler(req,res);res.writeHead(404);res.end();}catch(e){console.error('request error:',e.message);if(!res.headersSent)error(res,500,'INTERNAL_ERROR','เกิดข้อผิดพลาด');else res.end();}});
server.listen(Number(process.env.PORT || 3430),'0.0.0.0');
