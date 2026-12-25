"""Local read-only web terminal, Python HTTP/SQLite + C++17 analytics."""
from radar import radar
from intelligence import news, screen
import argparse, json, sqlite3, time, subprocess, sys, threading, webbrowser, shutil, math, re
from pathlib import Path
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
ROOT=Path(__file__).resolve().parent
EXE=ROOT/('whale_analytics.exe' if sys.platform=='win32' else 'whale_analytics')
BASE58=re.compile(r'^[1-9A-HJ-NP-Za-km-z]{32,44}$')
CHILD=None
DATA=ROOT

def build():
    compiler=shutil.which('g++') or shutil.which('clang++')
    if compiler: subprocess.run([compiler,'-std=c++17','-O2',str(ROOT/'analytics.cpp'),'-o',str(EXE)],check=True,cwd=ROOT)
    elif shutil.which('cl'): subprocess.run(['cl','/nologo','/std:c++17','/EHsc','/O2','analytics.cpp','/Fe:'+str(EXE)],check=True,cwd=ROOT)
    else: raise RuntimeError('Compiler C++ tidak ditemukan. Baca README untuk instalasi MSYS2 atau Visual Studio Build Tools.')

def finite(x,default=0):
    try:
        v=float(x); return v if math.isfinite(v) else default
    except (ValueError,TypeError): return default

def analytics(rows):
    lines=[]
    for r in rows:
        a=r.get('address',''); q=r.get('quote'); s=r.get('side'); amount=finite(r.get('amount'),-1)
        if BASE58.fullmatch(a or '') and q in ('SOL','USDC') and s in ('BUY','SELL') and amount>=0:
            lines.append(f"{a} {q} {s} {amount} {finite(r.get('delay_s'),-1)}")
    proc=subprocess.run([str(EXE)],input='\n'.join(lines),text=True,capture_output=True,timeout=8,check=True)
    out=[]
    for line in proc.stdout.splitlines():
        a,q,b,s,bi,se,d=line.split('\t');out.append(dict(address=a,quote=q,buys=int(b),sells=int(s),buy=float(bi),sell=float(se),median_delay=float(d)))
    return out

def snapshot():
    wallets=json.loads((DATA/'wallets.json').read_text(encoding='utf-8-sig')) if (DATA/'wallets.json').is_file() else []
    result=dict(wallets=wallets,rows=[],stats=[],total=0,checked=int(time.time()),ready=False,error='',engine='C++17',tracker='external / unknown' if CHILD is None else ('running' if CHILD.poll() is None else 'stopped'))
    try:
        with sqlite3.connect((DATA/'tracker.db').as_uri()+'?mode=ro',uri=True,timeout=3) as db:
            db.row_factory=sqlite3.Row
            result['total']=db.execute('SELECT COUNT(*) FROM trades').fetchone()[0]
            result['rows']=[dict(r) for r in db.execute('SELECT * FROM trades ORDER BY CAST(timestamp AS INTEGER) DESC, signature DESC LIMIT 5000')]
        result['ready']=True
    except sqlite3.Error: result['error']='Database belum tersedia atau sedang terkunci.'
    try: result['stats']=analytics(result['rows'])
    except (OSError,ValueError,subprocess.SubprocessError): result['engine']='unavailable'
    return result

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        try:
            if self.path=='/market': body=(ROOT/'terminal.html').read_bytes();typ='text/html; charset=utf-8'
            elif self.path in ('/','/radar'): body=(ROOT/'radar.html').read_bytes();typ='text/html; charset=utf-8'
            elif self.path in ('/news','/screen'):
                data=news(int(time.time()//300)) if self.path=='/news' else screen(DATA)
                body=json.dumps(data,allow_nan=False).encode();typ='application/json'
            elif self.path.startswith('/feed/'): body=radar(self.path[6:]);typ='application/json'
            elif self.path=='/api': body=json.dumps(snapshot(),allow_nan=False).encode();typ='application/json'
            else: self.send_error(404);return
            self.send_response(200);self.send_header('Content-Type',typ);self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff');self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body)
        except (BrokenPipeError,ConnectionResetError): pass
        except Exception: self.send_error(500,'Local dashboard error')
    def log_message(self,*args):pass

def main():
    global CHILD, DATA
    p=argparse.ArgumentParser();p.add_argument('--build',action='store_true');p.add_argument('--with-tracker',action='store_true');p.add_argument('--no-browser',action='store_true');p.add_argument('--port',type=int,default=8765);p.add_argument('--data-dir',type=Path,default=ROOT);a=p.parse_args()
    DATA=a.data_dir.resolve()
    if not DATA.is_dir(): p.error('Folder data tidak ditemukan.')
    if DATA!=ROOT and a.with_tracker: p.error('Jalankan collector secara terpisah untuk --data-dir.')
    if a.build or not EXE.exists() or EXE.stat().st_mtime<(ROOT/'analytics.cpp').stat().st_mtime:
        try: build(); print('C++ engine compiled.',flush=True)
        except (RuntimeError,subprocess.SubprocessError) as e: sys.exit(str(e))
    if a.build:return
    if a.with_tracker and not all((ROOT/f).is_file() for f in ('wallets.json','tracker.py')):sys.exit('External tracker and wallets.json required for --with-tracker')
    server=ThreadingHTTPServer(('127.0.0.1',a.port),Handler)
    try:
        if a.with_tracker:CHILD=subprocess.Popen([sys.executable,'-u',str(ROOT/'tracker.py')],cwd=ROOT)
        url=f'http://127.0.0.1:{a.port}';print('Whale Terminal V5 | '+url+' | Ctrl+C untuk berhenti',flush=True)
        if not a.no_browser:threading.Timer(.6,lambda:webbrowser.open(url)).start()
        server.serve_forever()
    except KeyboardInterrupt:pass
    finally:
        server.server_close()
        if CHILD and CHILD.poll() is None:CHILD.terminate();CHILD.wait()
if __name__=='__main__':main()

