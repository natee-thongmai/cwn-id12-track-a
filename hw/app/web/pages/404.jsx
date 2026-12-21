// B06 · unknown paths: Thai message + build-stamp (stamp loads /api/build on the client).
import Head from 'next/head';
import BuildStamp from '../components/BuildStamp';

const CSS = `
body{margin:0;font-family:"Sarabun","Noto Sans Thai",Tahoma,system-ui,sans-serif;background:#f4f6f8;color:#1d2733}
.page{min-height:100vh;display:flex;flex-direction:column}
.main{flex:1;padding:40px 20px;text-align:center}
.stamp{padding:8px 20px;background:#e6ebf0;color:#3b4652;font-family:ui-monospace,Consolas,monospace;font-size:.8rem;text-align:center}
`;

export default function NotFound() {
  return (
    <>
      <Head><title>ไม่พบหน้า · RoadCount</title></Head>
      <style dangerouslySetInnerHTML={{ __html: CSS }} />
      <div className="page">
        <main className="main">
          <img src="/roadcount-logo.png" alt="RoadCount" width="64" height="64" />
          <h1 data-testid="not-found-message">ไม่พบหน้าที่ต้องการ</h1>
          <p><a href="/">กลับหน้าแรก</a></p>
        </main>
        <BuildStamp />
      </div>
    </>
  );
}
