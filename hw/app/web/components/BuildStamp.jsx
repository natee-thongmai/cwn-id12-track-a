// B06 · build-stamp footer shown at the bottom of every page (CONTRACT §5.2).
// Text: "<STUDENT_TAG> · <AI_MODE> · <commit 7> · <UTC YYYY-MM-DDTHH:MM:SSZ>" (+ " · vast:<id>" in GPU mode).
// The clock is the server's (/api/build), resynced every 30 s and ticking every 1 s.
import { useEffect, useRef, useState } from 'react';

const str = v => (v === null || v === undefined ? '' : String(v));
const utcSeconds = ms => new Date(ms).toISOString().slice(0, 19) + 'Z';

export default function BuildStamp({ initial = null }) {
  const [info, setInfo] = useState(initial);
  const [utc, setUtc] = useState(initial && initial.utc ? initial.utc.slice(0, 19) + 'Z' : '');
  const offset = useRef(initial && initial.utc ? Date.parse(initial.utc) - Date.now() : 0);

  useEffect(() => {
    let alive = true;
    const sync = async () => {
      try {
        const sent = Date.now();
        const r = await fetch('/api/build', { credentials: 'same-origin', cache: 'no-store' });
        const body = r.ok ? await r.json() : null;
        if (alive && body) {
          offset.current = Date.parse(body.utc) - (sent + Date.now()) / 2;
          setInfo(body);
          setUtc(utcSeconds(Date.now() + offset.current));
        }
      } catch {}
    };
    sync();
    const syncTimer = setInterval(sync, 30000);
    const clock = setInterval(() => setUtc(utcSeconds(Date.now() + offset.current)), 1000);
    return () => { alive = false; clearInterval(syncTimer); clearInterval(clock); };
  }, []);

  const tag = info ? str(info.tag) : '';
  const mode = info ? str(info.mode) : '';
  const commit = info ? str(info.commit).slice(0, 7) : '';
  const instance = info ? str(info.instance) : '';
  const text = info ? [tag, mode, commit, utc].join(' · ') + (mode === 'gpu' && instance ? ` · vast:${instance}` : '') : 'กำลังโหลดข้อมูลรุ่น…';
  return (
    <footer className="stamp" data-testid="build-stamp" data-tag={tag} data-mode={mode} data-commit={commit} data-utc={utc} data-instance={instance}>
      {text}
    </footer>
  );
}
