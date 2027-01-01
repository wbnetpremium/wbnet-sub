import asyncio, base64, json, os
from urllib.parse import urlparse
FILES = ['sub.txt','ru.txt','radar.txt','ss.txt','vmess.txt','ws-grpc.txt','trojan-ss.txt','hysteria2.txt']
SKIP = {'hysteria2.txt'}
def host_port(line):
    low = line.lower()
    try:
        if low.startswith('vmess://'):
            cfg = json.loads(base64.b64decode(line[8:] + '==').decode('utf-8','ignore'))
            return str(cfg.get('add','')).strip('[]'), int(cfg.get('port',0))
        if low.startswith('ss://'):
            rest = line[5:].split('#')[0].split('?')[0]
            hp = rest.rsplit('@',1)[1] if '@' in rest else base64.b64decode(rest + '==').decode('utf-8','ignore').rsplit('@',1)[1]
            u = urlparse('//' + hp)
            return u.hostname, u.port or 443
        u = urlparse(line)
        return u.hostname, u.port or 443
    except Exception:
        return None, None
async def check(sem, host, port, cache):
    key = (host, port)
    if key in cache: return cache[key]
    async with sem:
        if key in cache: return cache[key]
        try:
            reader, writer = await asyncio.wait_for(asyncio.open_connection(host, port), timeout=2.5)
            writer.close()
            try: await writer.wait_closed()
            except Exception: pass
            cache[key] = True
        except Exception:
            cache[key] = False
        return cache[key]
async def main():
    sem = asyncio.Semaphore(800); cache = {}
    for fname in FILES:
        if fname in SKIP or not os.path.exists(fname):
            print(fname, 'skipped'); continue
        lines = [l.strip() for l in open(fname) if l.strip()]
        targets = [host_port(l) for l in lines]
        results = await asyncio.gather(*[check(sem,h,p,cache) if h and p else asyncio.sleep(0,result=False) for h,p in targets])
        alive = [l for l,ok in zip(lines,results) if ok]
        print(fname, len(lines), '->', len(alive), 'alive')
        if lines and len(alive) < len(lines)*0.15:
            print(fname, 'guard: too few alive, keeping original'); continue
        open(fname,'w').write('\n'.join(alive) + ('\n' if alive else ''))
    if os.path.exists('sub.txt'):
        lines = [l.strip() for l in open('sub.txt') if l.strip()]
        parts = [lines[i:i+2500] for i in range(0,len(lines),2500)] or [[]]
        for i,chunk in enumerate(parts,1):
            open(f'sub{i}.txt','w').write('\n'.join(chunk)+'\n'); print(f'part {i}: {len(chunk)}')
        for stale in range(len(parts)+1,11):
            for f in (f'sub{stale}.txt',f'wbnet{stale}.yaml',f'sub{stale}.json'):
                if os.path.exists(f): os.remove(f)
asyncio.run(main())
