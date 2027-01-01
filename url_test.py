import asyncio, base64, json, os, re, subprocess, sys, time, urllib.request, urllib.parse
TXT, YAML = sys.argv[1], sys.argv[2]
TEST_URL = 'https://www.gstatic.com/generate_204'
def line_name(line):
    if line.lower().startswith('vmess://'):
        try:
            cfg = json.loads(base64.b64decode(line[8:] + '==').decode('utf-8','ignore'))
            return cfg.get('ps','')
        except Exception:
            return ''
    return urllib.parse.unquote(line.split('#',1)[1]) if '#' in line else ''
lines = [l.strip() for l in open(TXT) if l.strip()]
def norm(n):
    n = urllib.parse.unquote(n)
    n = re.sub(r'[^A-Za-z0-9]+', '-', n).strip('-').lower()
    return n
by_name = {}
for l in lines:
    n = line_name(l)
    if n: by_name[norm(n)] = l
yaml_text = open(YAML).read()
yaml_text = re.sub(r'^password:', '      password:', yaml_text, flags=re.M)
names = re.findall(r'^\s*- name:\s*"?([^"\n]+)"?\s*$', yaml_text, re.M)
print(TXT, 'lines', len(lines), 'proxies in yaml', len(names))
proxies_part = yaml_text[yaml_text.find('proxies:'):]
for marker in ('\nproxy-groups:', '\nrules:'):
    idx = proxies_part.find(marker)
    if idx > 0: proxies_part = proxies_part[:idx]
config = "mixed-port: 17890\nexternal-controller: 127.0.0.1:19090\nmode: rule\nlog-level: silent\n" + proxies_part + "\nproxy-groups:\n  - name: PROXY\n    type: select\n    proxies:\n      - DIRECT\nrules:\n  - MATCH,DIRECT\n"
open('/tmp/mihomo-test.yaml','w').write(config)
proc = subprocess.Popen(['/tmp/mihomo','-f','/tmp/mihomo-test.yaml'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
try:
    for _ in range(50):
        try:
            urllib.request.urlopen('http://127.0.0.1:19090/version', timeout=1); break
        except Exception:
            time.sleep(0.2)
    async def delay(sem, name):
        async with sem:
            q = urllib.parse.urlencode({'url': TEST_URL, 'timeout': 5000})
            url = f"http://127.0.0.1:19090/proxies/{urllib.parse.quote(name, safe='')}/delay?{q}"
            def fetch():
                try:
                    with urllib.request.urlopen(url, timeout=8) as r:
                        return json.loads(r.read()).get('delay')
                except Exception:
                    return None
            return name, await asyncio.to_thread(fetch)
    async def main():
        sem = asyncio.Semaphore(50)
        return await asyncio.gather(*[delay(sem,n) for n in names])
    results = asyncio.run(main())
finally:
    proc.terminate()
alive_names = [n for n,d in results if d]
print(TXT, 'url-alive', len(alive_names), 'of', len(names))
alive_lines = [by_name[norm(n)] for n in alive_names if norm(n) in by_name]
print(TXT, 'mapped lines', len(alive_lines))
if lines and len(alive_lines) >= len(lines)*0.05:
    open(TXT,'w').write('\n'.join(alive_lines) + ('\n' if alive_lines else ''))
    print(TXT, 'filtered to', len(alive_lines))
else:
    print(TXT, 'guard: keeping original')
