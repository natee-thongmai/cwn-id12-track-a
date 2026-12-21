import http from 'node:http';
import { mockParse, mockHttpStatus } from './mock-rules.mjs';
const counts = new Map();
const size = Number(process.env.MOCK_IMGSZ || 640);
function dimensions(b) {
  if (b.length >= 24 && b.subarray(0,8).toString('hex') === '89504e470d0a1a0a') return [b.readUInt32BE(16),b.readUInt32BE(20)];
  if (b.length < 4 || b[0] !== 255 || b[1] !== 216) return [size,size];
  let i=2; while(i+4<b.length) { if(b[i++]!==255) continue; let m=b[i++]; while(m===255 && i<b.length) m=b[i++]; if(m===216 || m===217 || m===1 || (m>=208 && m<=215)) continue; if(i+2>b.length) break; const n=b.readUInt16BE(i); if(n<2 || i+n>b.length) break; if([192,193,194,195,197,198,199,201,202,203,205,206,207].includes(m) && n>=7) return [b.readUInt16BE(i+5),b.readUInt16BE(i+3)]; i+=n; } return [size,size];
}
http.createServer(async (req,res) => {
  const send=(s,o)=>{res.writeHead(s,{'content-type':'application/json'});res.end(JSON.stringify(o));};
  if(req.method==='GET' && req.url==='/health') return send(200,{status:'ok',model:'mock',port:Number(process.env.MOCK_PORT)});
  if(process.env.AI_API_KEY && req.headers.authorization !== 'Bearer '+process.env.AI_API_KEY) return send(401,{error:'unauthorized'});
  if(req.method!=='POST' || req.url!=='/predict') return send(404,{error:'not_found'});
  try {
    const chunks=[]; for await(const chunk of req) chunks.push(chunk);
    const request=new Request('http://localhost/predict',{method:'POST',headers:{'content-type':req.headers['content-type']},body:Buffer.concat(chunks)});
    const file=(await request.formData()).get('file'); if(!file || typeof file==='string') return send(400,{error:'no_file'});
    const name=file.name.split(/[\\/]/).pop().toLowerCase();
    const key=req.headers['x-item-id'] || name; const attempt=Number(req.headers['x-attempt']) || ((counts.get(key)||0)+1); counts.set(key,attempt);
    await new Promise(r=>setTimeout(r,Math.max(0,Number(process.env.MOCK_DELAY_MS || 0))));
    if(mockHttpStatus(name, attempt) === 500) return send(500,{error:'mock_failure'});
    const parsed=mockParse(name); const numbers=[parsed.car,parsed.bus,parsed.truck];
    const [w,h]=dimensions(Buffer.from(await file.arrayBuffer())); const boxes=[]; let seed=0; for(const c of name) seed=(seed*31+c.charCodeAt(0))>>>0;
    for(const [j,cls] of ['car','bus','truck'].entries()) for(let i=0;i<numbers[j];i++) { const k=boxes.length; boxes.push({cls,conf:(30+((seed+k*17)%70))/100,xyxy:[0,0,Math.max(1,w),Math.max(1,h)]}); }
    boxes.push({cls:'car',conf:0.12,xyxy:[0,0,Math.max(1,w),Math.max(1,h)]});
    return send(200,{tag:process.env.STUDENT_TAG,model:'mock',raw:{boxes,conf_threshold:Number(process.env.MOCK_CONF_THRESHOLD || 0.25),imgsz:size}});
  } catch(e) { return send(400,{error:'bad_request'}); }
}).listen(Number(process.env.MOCK_PORT),'0.0.0.0');
