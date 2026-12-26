#!/usr/bin/env python3
"""Fetch subscription sources, keep only valid VLESS Reality nodes,
write sub.txt (share links) and wbnet.yaml (mihomo)."""
import urllib.request, concurrent.futures, base64, re, uuid
from urllib.parse import urlparse, parse_qs, unquote, quote, urlencode

import yaml

urls = [l.strip() for l in open('subs.txt') if l.strip()]

def fetch(u):
    try:
        req = urllib.request.Request(u, headers={'User-Agent': 'clash-meta'})
        with urllib.request.urlopen(req, timeout=15) as r:
            return r.read(8000000)
    except Exception:
        return b''

with concurrent.futures.ThreadPoolExecutor(20) as ex:
    datas = list(ex.map(fetch, urls))

proxies, seen = [], set()


COUNTRIES={'US': 'USA', 'DE': 'Germany', 'NL': 'Netherlands', 'FR': 'France', 'GB': 'UK', 'FI': 'Finland', 'SE': 'Sweden', 'PL': 'Poland', 'TR': 'Turkey', 'AE': 'UAE', 'SG': 'Singapore', 'JP': 'Japan', 'KR': 'South Korea', 'HK': 'Hong Kong', 'TW': 'Taiwan', 'CA': 'Canada', 'AU': 'Australia', 'CH': 'Switzerland', 'AT': 'Austria', 'IT': 'Italy', 'ES': 'Spain', 'NO': 'Norway', 'DK': 'Denmark', 'CZ': 'Czechia', 'RO': 'Romania', 'BG': 'Bulgaria', 'UA': 'Ukraine', 'RU': 'Russia', 'KZ': 'Kazakhstan', 'AM': 'Armenia', 'GE': 'Georgia', 'AZ': 'Azerbaijan', 'LV': 'Latvia', 'LT': 'Lithuania', 'EE': 'Estonia', 'IE': 'Ireland', 'BE': 'Belgium', 'PT': 'Portugal', 'GR': 'Greece', 'HU': 'Hungary', 'SK': 'Slovakia', 'HR': 'Croatia', 'RS': 'Serbia', 'MD': 'Moldova', 'IN': 'India', 'ID': 'Indonesia', 'MY': 'Malaysia', 'TH': 'Thailand', 'VN': 'Vietnam', 'PH': 'Philippines', 'BR': 'Brazil', 'MX': 'Mexico', 'AR': 'Argentina', 'CL': 'Chile', 'ZA': 'South Africa', 'EG': 'Egypt', 'SA': 'Saudi Arabia', 'QA': 'Qatar', 'KW': 'Kuwait', 'IQ': 'Iraq', 'PK': 'Pakistan', 'AF': 'Afghanistan', 'UZ': 'Uzbekistan', 'KG': 'Kyrgyzstan', 'TJ': 'Tajikistan', 'TM': 'Turkmenistan', 'BY': 'Belarus', 'IS': 'Iceland', 'LU': 'Luxembourg', 'MT': 'Malta', 'CY': 'Cyprus', 'AL': 'Albania', 'MK': 'North Macedonia', 'ME': 'Montenegro', 'BA': 'Bosnia', 'SI': 'Slovenia', 'NZ': 'New Zealand', 'IL': 'Israel', 'LB': 'Lebanon', 'JO': 'Jordan', 'OM': 'Oman', 'BH': 'Bahrain'}
def country_of(name):
    m=re.search(r'[\U0001F1E6-\U0001F1FF]{2}', str(name or ''))
    if not m: return ''
    flag=m.group(0)
    code=''.join(chr(ord(c)-0x1F1E6+65) for c in flag)
    return flag+' '+COUNTRIES.get(code, code)

def add(p):
    if not isinstance(p, dict) or p.get('type') != 'vless':
        return
    ro = p.get('reality-opts') or {}
    pk = str(ro.get('public-key', '')).strip()
    if len(pk) != 43 or len(set(pk)) < 8:
        return
    try:
        raw = base64.urlsafe_b64decode(pk + '=')
        if len(raw) != 32:
            return
        uuid.UUID(str(p.get('uuid', '')))
        port = int(p.get('port', 0))
        if not 1 <= port <= 65535 or not p.get('server') or ' ' in str(p['server']):
            return
    except Exception:
        return
    key = (str(p['server']), port, str(p['uuid']))
    if key in seen:
        return
    seen.add(key)
    p = dict(p)
    c=country_of(p.get('name'))
    p['name'] = f"wbnet-{c}-{len(proxies)+1}" if c else f"wbnet-{len(proxies)+1}"
    proxies.append(p)

def parse_link(line):
    line = line.strip()
    if not line.lower().startswith('vless://'):
        return
    try:
        u = urlparse(line)
        q = {k: v[0] for k, v in parse_qs(u.query).items()}
        if q.get('security') != 'reality':
            return
        p = {'name': unquote(u.fragment) if u.fragment else 'wbnet',
             'type': 'vless', 'server': u.hostname, 'port': u.port or 443,
             'uuid': unquote(u.username or ''), 'udp': True, 'tls': True,
             'servername': q.get('sni') or q.get('host') or u.hostname,
             'client-fingerprint': q.get('fp', 'chrome'),
             'reality-opts': {'public-key': q.get('pbk', ''), 'short-id': q.get('sid', '')}}
        net = q.get('type', 'tcp')
        if net == 'ws':
            p['network'] = 'ws'
            p['ws-opts'] = {'path': q.get('path', '/'), 'headers': {'Host': q.get('host', '')}}
        elif net == 'grpc':
            p['network'] = 'grpc'
            p['grpc-opts'] = {'grpc-service-name': q.get('serviceName', '')}
        elif net in ('xhttp', 'splithttp'):
            p['network'] = 'xhttp'
            p['xhttp-opts'] = {'path': q.get('path', '/'), 'host': q.get('host', '')}
        if q.get('flow'):
            p['flow'] = q['flow']
        add(p)
    except Exception:
        pass

for data in datas:
    if not data:
        continue
    text = data.decode('utf-8', 'ignore')
    if 'proxies:' in text[:5000]:
        try:
            doc = yaml.safe_load(text)
            for p in (doc or {}).get('proxies', [])[:500]:
                add(p)
            continue
        except Exception:
            pass
    if '://' not in text[:2000]:
        try:
            text = base64.b64decode(re.sub(r'\s', '', text) + '==').decode('utf-8', 'ignore')
        except Exception:
            continue
    for line in text.splitlines()[:1000]:
        parse_link(line)

print('vless reality nodes:', len(proxies))

lines = []
for x in proxies:
    ro = x.get('reality-opts') or {}
    q = {'type': x.get('network', 'tcp'), 'security': 'reality',
         'pbk': ro.get('public-key', ''), 'sid': ro.get('short-id', ''),
         'sni': x.get('servername', ''), 'fp': x.get('client-fingerprint', 'chrome')}
    if x.get('flow'):
        q['flow'] = x['flow']
    net = x.get('network', 'tcp')
    if net == 'ws':
        wo = x.get('ws-opts') or {}
        q['path'] = wo.get('path', '/')
        q['host'] = (wo.get('headers') or {}).get('Host', '')
    if net == 'grpc':
        q['serviceName'] = (x.get('grpc-opts') or {}).get('grpc-service-name', '')
    if net == 'xhttp':
        xo = x.get('xhttp-opts') or {}
        q['path'] = xo.get('path', '/')
        q['host'] = xo.get('host', '')
    q = {k: v for k, v in q.items() if v not in ('', None)}
    lines.append(f"vless://{x['uuid']}@{x['server']}:{x['port']}?{urlencode(q)}#{quote(x['name'])}")

open('sub.txt', 'w').write('\n'.join(lines) + '\n')

names = [p['name'] for p in proxies]
doc = {'mixed-port': 7890, 'allow-lan': False, 'mode': 'rule', 'log-level': 'info',
       'ipv6': True, 'unified-delay': True,
       'dns': {'enable': True, 'enhanced-mode': 'fake-ip',
               'fake-ip-range': '198.18.0.1/16', 'nameserver': ['1.1.1.1', '8.8.8.8']},
       'proxies': proxies,
       'proxy-groups': [
           {'name': 'AUTO', 'type': 'url-test',
            'url': 'http://www.gstatic.com/generate_204', 'interval': 300,
            'tolerance': 50, 'proxies': names},
           {'name': 'SELECT', 'type': 'select', 'proxies': ['AUTO'] + names}],
       'rules': ['GEOIP,IR,DIRECT', 'MATCH,SELECT']}
yaml.safe_dump(doc, open('wbnet.yaml', 'w'), allow_unicode=True, sort_keys=False, width=200)


# --- separate Russian source (igareck), kept apart from main sub ---
proxies, seen = [], set()
ru = fetch('https://raw.githubusercontent.com/igareck/vpn-configs-for-russia/refs/heads/main/BLACK_VLESS_RUS.txt')
if ru:
    for line in ru.decode('utf-8','ignore').splitlines():
        parse_link(line)
for i,p in enumerate(proxies,1):
    p['name'] = p['name'].replace('wbnet-','wbnet-ru-',1)
print('ru nodes:', len(proxies))
lines=[]
for x in proxies:
    ro=x.get('reality-opts') or {}
    q={'type':x.get('network','tcp'),'security':'reality','pbk':ro.get('public-key',''),'sid':ro.get('short-id',''),'sni':x.get('servername',''),'fp':x.get('client-fingerprint','chrome')}
    if x.get('flow'): q['flow']=x['flow']
    q={k:v for k,v in q.items() if v not in ('',None)}
    lines.append(f"vless://{x['uuid']}@{x['server']}:{x['port']}?{urlencode(q)}#{quote(x['name'])}")
if len(lines)>=20:
    open('ru.txt','w').write('\n'.join(lines)+'\n')
    names=[p['name'] for p in proxies]
    doc={'mixed-port':7890,'allow-lan':False,'mode':'rule','log-level':'info','ipv6':True,'unified-delay':True,
         'dns':{'enable':True,'enhanced-mode':'fake-ip','fake-ip-range':'198.18.0.1/16','nameserver':['1.1.1.1','8.8.8.8']},
         'proxies':proxies,
         'proxy-groups':[{'name':'AUTO','type':'url-test','url':'http://www.gstatic.com/generate_204','interval':300,'tolerance':50,'proxies':names},
                         {'name':'SELECT','type':'select','proxies':['AUTO']+names}],
         'rules':['GEOIP,IR,DIRECT','MATCH,SELECT']}
    yaml.safe_dump(doc, open('ru.yaml','w'), allow_unicode=True, sort_keys=False, width=200)


# --- separate NodesRadar recommended source ---
proxies, seen = [], set()
rd = fetch('https://radarhub.top/v2ray.txt')
if rd:
    text = rd.decode('utf-8','ignore')
    if '://' not in text[:2000]:
        try: text = base64.b64decode(re.sub(r'\s','',text)+'==').decode('utf-8','ignore')
        except Exception: text=''
    for line in text.splitlines():
        parse_link(line)
for p in proxies:
    p['name'] = p['name'].replace('wbnet-','wbnet-radar-',1)
print('radar nodes:', len(proxies))
lines=[]
for x in proxies:
    ro=x.get('reality-opts') or {}
    q={'type':x.get('network','tcp'),'security':'reality','pbk':ro.get('public-key',''),'sid':ro.get('short-id',''),'sni':x.get('servername',''),'fp':x.get('client-fingerprint','chrome')}
    if x.get('flow'): q['flow']=x['flow']
    q={k:v for k,v in q.items() if v not in ('',None)}
    lines.append(f"vless://{x['uuid']}@{x['server']}:{x['port']}?{urlencode(q)}#{quote(x['name'])}")
if len(lines)>=10:
    open('radar.txt','w').write('\n'.join(lines)+'\n')
    names=[p['name'] for p in proxies]
    doc={'mixed-port':7890,'allow-lan':False,'mode':'rule','log-level':'info','ipv6':True,'unified-delay':True,
         'dns':{'enable':True,'enhanced-mode':'fake-ip','fake-ip-range':'198.18.0.1/16','nameserver':['1.1.1.1','8.8.8.8']},
         'proxies':proxies,
         'proxy-groups':[{'name':'AUTO','type':'url-test','url':'http://www.gstatic.com/generate_204','interval':300,'tolerance':50,'proxies':names},
                         {'name':'SELECT','type':'select','proxies':['AUTO']+names}],
         'rules':['GEOIP,IR,DIRECT','MATCH,SELECT']}
    yaml.safe_dump(doc, open('radar.yaml','w'), allow_unicode=True, sort_keys=False, width=200)

# --- wbnet-ss (Shadowsocks, separate) ---
SS_SOURCES = [
 "https://raw.githubusercontent.com/SoliSpirit/v2ray-configs/refs/heads/main/Protocols/ss.txt",
 "https://github.com/zengfr/free-vpn-subscribe/raw/main/vpn_sub_raw_shadowsocks.txt",
 
 "https://raw.githubusercontent.com/0xRadikal/Free-v2ray-Configs/main/protocols/shadowsocks.txt", "https://raw.githubusercontent.com/morpheusadam/v2ray-config/main/subs/bundles/shadowsocks.txt", "https://raw.githubusercontent.com/solnce-sb/kisel/main/sub/ss", "https://raw.githubusercontent.com/hussaroff/lte-universal-checked/main/whitelist.txt",
    "https://raw.githubusercontent.com/Au1rxx/free-vpn-subscriptions/main/output/v2ray-base64.txt",
    "https://raw.githubusercontent.com/nostalume/FreeNodes/HEAD/nodes/merged.txt",
    "https://raw.githubusercontent.com/zhuhaiuk/free-nodes/main/nodes.txt",
 
 
 
]
ss_links=[]
for src in SS_SOURCES:
    try:
        text=fetch(src).decode('utf-8','ignore')
    except Exception:
        continue
    for line in text.splitlines():
        line=line.strip()
        if line.startswith("ss://"):
            base=line.split("#")[0]
            ss_links.append(base)
ss_links=list(dict.fromkeys(ss_links))
if len(ss_links)>=10:
    named=[f"{l}#wbnet-ss-{i+1}" for i,l in enumerate(ss_links)]
    open("ss.txt","w").write("\n".join(named)+"\n")
    print("ss nodes:",len(named))

# --- wbnet-ss strict validation (real Shadowsocks only) ---
SS_CIPHERS = {"aes-128-gcm", "aes-256-gcm", "chacha20-ietf-poly1305", "xchacha20-ietf-poly1305", "aes-128-cfb", "aes-256-cfb", "chacha20", "chacha20-ietf", "rc4-md5", "2022-blake3-aes-128-gcm", "2022-blake3-aes-256-gcm", "2022-blake3-chacha20-poly1305", "none"}

def valid_ss(link):
    try:
        if not link.startswith("ss://"):
            return False
        rest = link[5:].split("#", 1)[0].strip()
        if not rest or any(c.isspace() for c in rest):
            return False
        query = rest.split("?", 1)[1] if "?" in rest else ""
        if any(k in query for k in ("security=", "pbk=", "sid=", "flow=", "sni=", "type=")):
            return False
        core = rest.split("?", 1)[0].rstrip("/")
        if "@" not in core:
            padded = core + "=" * (-len(core) % 4)
            core = base64.urlsafe_b64decode(padded).decode("utf-8", "strict")
            if "@" not in core:
                return False
        userinfo, hostport = core.rsplit("@", 1)
        hostport = hostport.split("/", 1)[0]
        if hostport.startswith("["):
            host, sep, port_s = hostport[1:].partition("]:")
            if not sep:
                return False
        else:
            host, sep, port_s = hostport.rpartition(":")
            if not sep:
                return False
        if not host or not re.fullmatch(r"[A-Za-z0-9._\-:]+", host):
            return False
        port = int(port_s)
        if not (1 <= port <= 65535):
            return False
        userinfo = unquote(userinfo)
        if ":" in userinfo:
            method, password = userinfo.split(":", 1)
        else:
            padded = userinfo + "=" * (-len(userinfo) % 4)
            decoded = base64.urlsafe_b64decode(padded).decode("utf-8", "strict")
            if ":" not in decoded:
                return False
            method, password = decoded.split(":", 1)
        return method.strip().lower() in SS_CIPHERS and bool(password.strip())
    except Exception:
        return False

ss_valid = []
for src in SS_SOURCES:
    try:
        text = fetch(src).decode("utf-8", "ignore")
    except Exception as e:
        print("ss source failed:", src, e)
        continue
    if "ss://" not in text:
        try:
            text = base64.b64decode(re.sub(r"\s", "", text) + "==").decode("utf-8", "ignore")
        except Exception:
            pass
    found = re.findall(r"ss://[^\s\"'<>]+", text)
    kept = [l.split("#", 1)[0] for l in found if valid_ss(l)]
    print("ss source:", src, "found", len(found), "valid", len(kept))
    ss_valid.extend(kept)
ss_valid = list(dict.fromkeys(ss_valid))
if len(ss_valid) >= 10:
    named = [f"{l}#wbnet-ss-{i+1}" for i, l in enumerate(ss_valid)]
    open("ss.txt", "w").write("\n".join(named) + "\n")
    print("ss valid nodes:", len(named))
else:
    print("ss valid nodes too few, keeping previous ss.txt:", len(ss_valid))
