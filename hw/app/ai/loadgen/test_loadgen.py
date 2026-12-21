import datetime
import http.server
import json
import tempfile
import threading
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
import loadgen
import selfcheck

class Handler(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        self.rfile.read(int(self.headers['Content-Length']))
        self.send_response(200)
        self.send_header('X-Request-Id', 'mock-id')
        self.send_header('X-Upstream', '127.0.0.1:8101')
        self.end_headers(); self.wfile.write(b'{}')
    def log_message(self, *args): pass

class TestLoadgen(unittest.TestCase):
    def test_mock_closed_loop_and_raw(self):
        server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True); thread.start()
        try:
            with tempfile.TemporaryDirectory() as d:
                image = Path(d)/'a.jpg'; image.write_bytes(b'image')
                args = SimpleNamespace(url='http://127.0.0.1:%d/predict' % server.server_port, tag='mock', config='c1')
                rows, _, _, _ = loadgen.run_level(args, [('a', image)], 2, 1, .05)
                self.assertGreater(len(rows), 2)
                self.assertEqual({r['user'] for r in rows}, {0, 1})
                self.assertTrue(all(r['status'] == 200 and r['request_id'] == 'mock-id' and r['t_end'] for r in rows))
                out = Path(d)/'raw.jsonl'; loadgen.append_level(out, rows)
                self.assertEqual(loadgen.read_rows(out), rows)
        finally:
            server.shutdown(); server.server_close(); thread.join()
    def test_summary_boundaries_and_failover(self):
        start = datetime.datetime(2026,1,1,tzinfo=datetime.timezone.utc)
        def t(seconds): return (start+datetime.timedelta(seconds=seconds)).isoformat(timespec='milliseconds').replace('+00:00','Z')
        def row(config, seconds, end, status=200):
            return dict(config=config,n=2,run=1,level_start=t(0),t_start=t(seconds),t_end=t(end),status=status,error=None if status==200 else 'HTTP 500')
        rows = [row('c3',9,9.1),row('c3',10,10.1),row('c3',69.9,70.1),row('c3',70,70.1),row('failover',29,31,500),row('failover',40,41,500)]
        result=loadgen.summarize(rows)
        self.assertEqual(result['c3']['levels'][0]['requests'],2)
        self.assertAlmostEqual(result['c3']['levels'][0]['p95_ms'],200, places=2)
        self.assertEqual(result['failover']['errors_30_40'],1)
        self.assertEqual(result['failover']['errors_40_90'],1)
        self.assertFalse(result['failover']['pass'])
        self.assertEqual(loadgen.percentile(list(range(1,21)), .95), 19)
    def test_no_silent_selfcheck_pass(self):
        self.assertFalse(selfcheck.compare({'capacity':2}, {'capacity':3}))

if __name__ == '__main__': unittest.main()
