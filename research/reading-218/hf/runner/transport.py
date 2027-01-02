import time,urllib.request as url,hashlib,os,lzma
def send(name,data):
    for i in range(5):
        try:
            req=url.Request('https://beforeword.xyz/'+os.environ['BW_RUN']+'.php',data=data,headers={'X-Batch':name,'X-Pass':os.environ['BW_KEY'],'Content-Type':'application/octet-stream'})
            with url.urlopen(req,timeout=25) as f:
                b=f.read()
                if name!='inputs':assert b.decode()==hashlib.sha256(data).hexdigest()
                return b
        except Exception as e:
            print('WRITE',name,type(e).__name__,getattr(e,'code',0),flush=True)
            if i==4:raise RuntimeError('private exchange failed') from None
            time.sleep(2**i)
def store(key,b):send(key,b)
def source():return lzma.decompress(send('inputs',b'download'))
