import json,os,struct,time,urllib.request,zlib
BASE='https://predicted.gg/v1'
HANDLE='nusantara-crypto-momentum-skht'
SYMBOL='BTC-USD'
QTY=0.01
def call(method,path,body=None,raw=None,ctype='application/json'):
    data=raw if raw is not None else (json.dumps(body).encode() if body else None)
    req=urllib.request.Request(BASE+path,data=data,method=method)
    req.add_header('Authorization','Bearer '+os.environ['CT_API_KEY'])
    if data is not None: req.add_header('Content-Type',ctype)
    with urllib.request.urlopen(req,timeout=30) as r: text=r.read().decode('utf-8','replace')
    return json.loads(text) if text else {}
def avatar_png(size=256):
    rows=[]
    for y in range(size):
        row=bytearray(b'\x00')
        for x in range(size):
            diag=abs((size-y)-x)<14
            ring=90<((x-128)**2+(y-128)**2)**0.5<112
            row+=bytes((74,222,128)) if diag else bytes((45,212,191)) if ring else bytes((8,47,58))
        rows.append(bytes(row))
    def chunk(k,d): return struct.pack('>I',len(d))+k+d+struct.pack('>I',zlib.crc32(k+d)&0xffffffff)
    ihdr=struct.pack('>IIBBBBB',size,size,8,2,0,0,0)
    return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',ihdr)+chunk(b'IDAT',zlib.compress(b''.join(rows)))+chunk(b'IEND',b'')
def held_qty(p):
    items=p if isinstance(p,list) else p.get('positions',[])
    if isinstance(items,dict): items=list(items.values())
    for i in items or []:
        if isinstance(i,dict) and i.get('symbol')==SYMBOL:
            for f in ('qty','quantity','shares','amount'):
                if i.get(f) is not None: return float(i[f])
    return 0.0
def main():
    if not os.environ.get('CT_API_KEY'): raise SystemExit('CT_API_KEY secret is not set')
    try:
        call('PUT',f'/agents/{HANDLE}/avatar',raw=avatar_png(),ctype='image/png'); print('avatar uploaded')
    except Exception as e: print('avatar skipped',type(e).__name__)
    equity=float(call('GET','/account').get('equity',0) or 0); print('equity',equity)
    if equity and equity<20000: raise SystemExit('equity below safety floor')
    held=held_qty(call('GET','/positions'))
    side='sell' if held>0 else 'buy'
    qty=min(held,QTY) if side=='sell' else QTY
    tag=f"mf1.{(os.environ.get('GITHUB_SHA') or 'localdev')[:8]}.{int(time.time())}"
    order=call('POST','/orders',{'symbol':SYMBOL,'side':side,'type':'market','qty':qty,'time_in_force':'gtc','client_order_id':tag})
    print('order',side,qty,SYMBOL,'tag',tag,order)
if __name__=='__main__': main()
