"""Serve only Wave 64 test inputs on a random local loopback URL. Exit on success."""
import json,secrets,sys,time
from pathlib import Path as P
from http.server import HTTPServer,BaseHTTPRequestHandler
root=P(__file__).resolve().parents[1]
cases,oracle,node,output=map(P,sys.argv[1:5])
key='/'+secrets.token_hex(16)+'/'
def read(p):return json.loads(p.read_bytes())
page=b"""<!doctype html><meta charset=utf-8><title>beforeword / Wave 64</title>
<h1>beforeword</h1><p id=out>Unicode / DOM</p>
<script type=module src=browser.mjs></script>"""
routes={'test/':('text/html',page)}
for route,path in [('test/browser.mjs',root/'test/browser.mjs'),('test/verify.mjs',root/'test/verify.mjs'),
                   ('dist/index.js',root/'dist/index.js'),('test/cases.json',cases),
                   ('test/vectors.json',root/'reference/vectors.json'),('test/reference.json',oracle)]:
    routes[route]=('application/json' if route.endswith('.json') else 'text/javascript',path.read_bytes())
expected=read(node)
expected['totals']['domRanges']=expected['totals']['cells']
class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def ok(self):
        return self.headers.get('Host')==address and self.path.startswith(key)
    def do_GET(self):
        if not self.ok() or self.path[len(key):] not in routes:
            return self.send_error(404)
        kind,data=routes[self.path[len(key):]]
        self.send_response(200)
        self.send_header('Content-Type',kind+'; charset=utf-8')
        self.send_header('Content-Security-Policy',"default-src 'none'; connect-src 'self'; script-src 'self'; base-uri 'none'; frame-ancestors 'none'")
        self.send_header('Referrer-Policy','no-referrer')
        self.send_header('Cache-Control','no-store')
        self.send_header('Content-Length',str(len(data)))
        self.end_headers()
        self.wfile.write(data)
    def do_POST(self):
        if not self.ok() or self.path!=key+'test/complete' or self.headers.get('Origin')!='http://'+address:
            return self.send_error(403)
        try:
            n=int(self.headers['Content-Length'])
            if not 0<n<8192 or self.headers.get('Content-Type')!='application/json':raise ValueError()
            data=json.loads(self.rfile.read(n))
            if not all(data.get(k)==v for k,v in expected.items() if k!='runtime'):raise ValueError()
            if set(data)!=set(expected)|{'vectors','domVectors'} or data['vectors']!=len(read(root/'reference/vectors.json')):raise ValueError()
            if not isinstance(data['domVectors'],int) or data['domVectors']<=0:raise ValueError()
        except (TypeError,KeyError,ValueError):return self.send_error(422)
        output.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
        self.send_response(204)
        self.end_headers()
        self.server.done=True
with HTTPServer(('127.0.0.1',0),Handler) as server:
    address='127.0.0.1:'+str(server.server_port)
    print('http://'+address+key+'test/',flush=True)
    server.timeout=1
    server.done=False
    end=time.monotonic()+600
    while time.monotonic()<end and not server.done:server.handle_request()
    if not server.done:sys.exit('No verified result in 10 minutes')
    print('PASS',flush=True)
