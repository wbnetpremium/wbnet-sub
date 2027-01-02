#!/usr/bin/env python3
"""Fetch subscription sources, keep only valid VLESS Reality nodes,
write sub.txt (share links) and wbnet.yaml (mihomo)."""
import urllib.request, concurrent.futures, base64, re, uuid, json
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

proxies, seen = [], set(); MAIN_PHASE = True
# main-only enrichment


COUNTRIES={'US': 'USA', 'DE': 'Germany', 'NL': 'Netherlands', 'FR': 'France', 'GB': 'UK', 'FI': 'Finland', 'SE': 'Sweden', 'PL': 'Poland', 'TR': 'Turkey', 'AE': 'UAE', 'SG': 'Singapore', 'JP': 'Japan', 'KR': 'South Korea', 'HK': 'Hong Kong', 'TW': 'Taiwan', 'CA': 'Canada', 'AU': 'Australia', 'CH': 'Switzerland', 'AT': 'Austria', 'IT': 'Italy', 'ES': 'Spain', 'NO': 'Norway', 'DK': 'Denmark', 'CZ': 'Czechia', 'RO': 'Romania', 'BG': 'Bulgaria', 'UA': 'Ukraine', 'RU': 'Russia', 'KZ': 'Kazakhstan', 'AM': 'Armenia', 'GE': 'Georgia', 'AZ': 'Azerbaijan', 'LV': 'Latvia', 'LT': 'Lithuania', 'EE': 'Estonia', 'IE': 'Ireland', 'BE': 'Belgium', 'PT': 'Portugal', 'GR': 'Greece', 'HU': 'Hungary', 'SK': 'Slovakia', 'HR': 'Croatia', 'RS': 'Serbia', 'MD': 'Moldova', 'IN': 'India', 'ID': 'Indonesia', 'MY': 'Malaysia', 'TH': 'Thailand', 'VN': 'Vietnam', 'PH': 'Philippines', 'BR': 'Brazil', 'MX': 'Mexico', 'AR': 'Argentina', 'CL': 'Chile', 'ZA': 'South Africa', 'EG': 'Egypt', 'SA': 'Saudi Arabia', 'QA': 'Qatar', 'KW': 'Kuwait', 'IQ': 'Iraq', 'PK': 'Pakistan', 'AF': 'Afghanistan', 'UZ': 'Uzbekistan', 'KG': 'Kyrgyzstan', 'TJ': 'Tajikistan', 'TM': 'Turkmenistan', 'BY': 'Belarus', 'IS': 'Iceland', 'LU': 'Luxembourg', 'MT': 'Malta', 'CY': 'Cyprus', 'AL': 'Albania', 'MK': 'North Macedonia', 'ME': 'Montenegro', 'BA': 'Bosnia', 'SI': 'Slovenia', 'NZ': 'New Zealand', 'IL': 'Israel', 'LB': 'Lebanon', 'JO': 'Jordan', 'OM': 'Oman', 'BH': 'Bahrain'}
def country_of(name):
    m=re.search(r'[\U0001F1E6-\U0001F1FF]{2}', str(name or ''))
    if not m: return ''
    flag=m.group(0)
    code=''.join(chr(ord(c)-0x1F1E6+65) for c in flag)
    return flag+' '+COUNTRIES.get(code, code)

def flag_of(code):
    return ''.join(chr(0x1F1E6+ord(c)-65) for c in code)

COUNTRY_ALIASES = {'UNITED STATES':'US','UNITED KINGDOM':'GB','GREAT BRITAIN':'GB','HOLLAND':'NL','CZECHIA':'CZ','SOUTH KOREA':'KR','UAE':'AE','EMIRATES':'AE'}
AMBIGUOUS_CODES = {'IN','AT','BE','IT','AM','DO','SO','TO','ME','MY','ID','IS'}

def country_from_remark(name):
    s = str(name or '')
    c = country_of(s)
    if c and c.rsplit(' ',1)[-1] in COUNTRIES.values():
        return c
    upper = s.upper()
    for code, country in sorted(COUNTRIES.items(), key=lambda kv: -len(kv[1])):
        if re.search(r'(?<![A-Z])'+re.escape(country.upper())+r'(?![A-Z])', upper):
            return flag_of(code)+' '+country
    for alias, code in COUNTRY_ALIASES.items():
        if re.search(r'(?<![A-Z])'+re.escape(alias)+r'(?![A-Z])', upper):
            return flag_of(code)+' '+COUNTRIES[code]
    for code in re.findall(r'(?<![A-Za-z])([A-Z]{2})(?![A-Za-z])', s):
        if code in COUNTRIES and code not in AMBIGUOUS_CODES:
            return flag_of(code)+' '+COUNTRIES[code]
    return ''

def host_for_link(server):
    h = str(server).strip().strip('[]')
    return '['+h+']' if ':' in h else h

def fix_ipv6_link(line):
    m = re.match(r'(vless://[^@/]+@)([^/?#]+)(.*)', line, re.I)
    if not m:
        return line
    auth, hostport, rest = m.groups()
    if hostport.startswith('[') or hostport.count(':') < 2:
        return line
    host, sep, port = hostport.rpartition(':')
    if sep and port.isdigit() and ':' in host:
        return auth+'['+host+']:'+port+rest
    return line

def geoip_countries(hosts):
    out = {}
    hosts = list(dict.fromkeys(hosts))
    for i in range(0, len(hosts), 100):
        chunk = hosts[i:i+100]
        try:
            body = json.dumps([{'query':h,'fields':'status,country,countryCode,query'} for h in chunk]).encode()
            req = urllib.request.Request('http://ip-api.com/batch', data=body, headers={'Content-Type':'application/json','User-Agent':'wbnet-sub-build'})
            with urllib.request.urlopen(req, timeout=10) as r:
                rows = json.loads(r.read())
        except Exception as e:
            print('geoip batch failed:', e)
            continue
        for h, row in zip(chunk, rows if isinstance(rows, list) else []):
            try:
                code = str(row.get('countryCode') or '').upper()
                if row.get('status') == 'success' and re.fullmatch(r'[A-Z]{2}', code):
                    country = COUNTRIES.get(code) or str(row.get('country') or '').strip()
                    if country:
                        out[h] = flag_of(code)+' '+country
            except Exception:
                pass
    return out

def enrich_main():
    global MAIN_PHASE; MAIN_PHASE = False
    unnamed, remark_named = [], 0
    for idx, p in enumerate(proxies):
        remark = p.pop('_remark', '')
        if not re.fullmatch(r'wbnet-[0-9]+', str(p.get('name',''))):
            continue
        c = country_from_remark(remark)
        if c:
            p['name'] = f"wbnet-{c}-{idx+1}"
            remark_named += 1
        else:
            unnamed.append((idx, p))
    hosts = [str(p.get('server','')).strip().strip('[]') for _, p in unnamed]
    geo = geoip_countries([h for h in hosts if h]) if unnamed else {}
    still = 0
    for (idx, p), h in zip(unnamed, hosts):
        c = geo.get(h)
        if c:
            p['name'] = f"wbnet-{c}-{idx+1}"
        else:
            still += 1
    print(f'main country enrichment: unnamed={remark_named+len(unnamed)} remark={remark_named} geoip={len(unnamed)-still} still wbnet-<number>={still}')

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
    if MAIN_PHASE: p['_remark'] = p.get('name',''); p['server'] = str(p.get('server','')).strip().strip('[]')
    c=country_of(p.get('name'))
    p['name'] = f"wbnet-{c}-{len(proxies)+1}" if c else f"wbnet-{len(proxies)+1}"
    proxies.append(p)

def parse_link(line):
    line = line.strip()
    if not line.lower().startswith('vless://'):
        return
    try:
        if MAIN_PHASE: line = fix_ipv6_link(line)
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

for _src_i, data in enumerate(datas):
    _before = len(proxies)
    if not data:
        print('main source:', urls[_src_i], 'added:', 0)
        continue
    text = data.decode('utf-8', 'ignore')
    if 'proxies:' in text[:5000]:
        try:
            doc = yaml.safe_load(text)
            for p in (doc or {}).get('proxies', [])[:500]:
                add(p)
            print('main source:', urls[_src_i], 'added:', len(proxies) - _before)
            continue
        except Exception:
            pass
    if '://' not in text[:2000]:
        try:
            text = base64.b64decode(re.sub(r'\s', '', text) + '==').decode('utf-8', 'ignore')
        except Exception:
            print('main source:', urls[_src_i], 'added:', 0)
            continue
    for line in text.splitlines()[:1000]:
        parse_link(line)
    print('main source:', urls[_src_i], 'added:', len(proxies) - _before)

print('vless reality nodes:', len(proxies))

enrich_main()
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
    lines.append(f"vless://{x['uuid']}@{host_for_link(x['server'])}:{x['port']}?{urlencode(q)}#{quote(x['name'])}")

import os as _os_main
_main_prev = sum(1 for _l in open('sub.txt') if _l.strip()) if _os_main.path.exists('sub.txt') else 0
_main_marker = 'main-collapse-guard.txt'
_main_collapsed = _main_prev > 100 and len(lines) * 5 < _main_prev * 4
_main_hold = _main_collapsed and not _os_main.path.exists(_main_marker)
if _main_hold:
    open(_main_marker, 'w').write('collapsed')
    print('WARNING main collapse guard: keeping previous sub.txt with', _main_prev, 'lines; new only', len(lines))
elif _os_main.path.exists(_main_marker):
    _os_main.remove(_main_marker)
if not _main_hold:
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
yaml.safe_dump(doc, open('wbnet.yaml', 'w'), allow_unicode=True, sort_keys=False, width=200) if not _main_hold else None


# --- separate Russian source (igareck), kept apart from main sub ---
proxies, seen = [], set()
for _ru_url in ('https://raw.githubusercontent.com/igareck/vpn-configs-for-russia/refs/heads/main/BLACK_VLESS_RUS.txt',
                'https://raw.githubusercontent.com/igareck/vpn-configs-for-russia/refs/heads/main/Vless-Reality-White-Lists-Rus-Mobile.txt'):
    ru = fetch(_ru_url)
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
if len(lines)>=5:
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
    # igareck BLACK_SS removed: found 147, valid 0
 "https://raw.githubusercontent.com/SoliSpirit/v2ray-configs/refs/heads/main/Protocols/ss.txt",
 "https://github.com/zengfr/free-vpn-subscribe/raw/main/vpn_sub_raw_shadowsocks.txt",
 
 "https://raw.githubusercontent.com/0xRadikal/Free-v2ray-Configs/main/protocols/shadowsocks.txt", "https://raw.githubusercontent.com/morpheusadam/v2ray-config/main/subs/bundles/shadowsocks.txt", "https://raw.githubusercontent.com/solnce-sb/kisel/main/sub/ss", "https://raw.githubusercontent.com/hussaroff/lte-universal-checked/main/whitelist.txt",
    "https://raw.githubusercontent.com/Au1rxx/free-vpn-subscriptions/main/output/v2ray-base64.txt",
    
    "https://raw.githubusercontent.com/zhuhaiuk/free-nodes/main/nodes.txt","https://raw.githubusercontent.com/Berlinye555/vpn-node-crawler/main/output/sub.base64","https://github.com/learnLi/free-nodes/releases/latest/download/list.txt",
    "https://nodepulse.badhope.top/v2ray.txt",
    "https://raw.githubusercontent.com/such757/freeip/main/output/residential.txt",
    "https://raw.githubusercontent.com/such757/freeip/main/output/v2ray.txt",
"https://raw.githubusercontent.com/3inker/v2ray-subscription/main/subs/all_not_ru.txt",
"https://raw.githubusercontent.com/3inker/v2ray-subscription/main/subs/all_ru.txt",
"https://raw.githubusercontent.com/ProblemTheCode/SylphNet-public/main/sub/sub_plain.txt",
"https://raw.githubusercontent.com/CNT-Cafe/Public-Configs/main/%E2%9C%A7%20Public%20Configs",
 
 
 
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
# --- wbnet-ss strict validation (real Shadowsocks only) ---
SS_CIPHERS = {"aes-128-gcm", "aes-256-gcm", "chacha20-ietf-poly1305", "xchacha20-ietf-poly1305", "aes-128-cfb", "aes-256-cfb", "chacha20", "chacha20-ietf", "rc4-md5", "2022-blake3-aes-128-gcm", "2022-blake3-aes-256-gcm", "2022-blake3-chacha20-poly1305", "none"}

def valid_ss(link):
    try:
        if not link.startswith("ss://"):
            return False
        rest = link[5:].split("#", 1)[0].strip()
        if not rest or any(c.isspace() for c in rest) or ("@" in rest and ":" in rest.rsplit("@", 1)[0] and "/" in rest.rsplit("@", 1)[0]):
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
import os as _os_ss
_ss_marker = "ss-collapse-guard.txt"
_ss_prev = sum(1 for _l in open("ss.txt") if _l.strip()) if _os_ss.path.exists("ss.txt") else 0
_ss_collapsed = _ss_prev > 100 and len(ss_valid) * 2 < _ss_prev
if _ss_collapsed and not _os_ss.path.exists(_ss_marker):
    open(_ss_marker, "w").write("collapsed")
    print("WARNING ss collapse guard: keeping previous ss.txt with", _ss_prev, "lines; new valid only", len(ss_valid))
elif len(ss_valid) >= 10:
    if _ss_collapsed:
        print("WARNING ss collapse guard: second collapsed run, publishing smaller ss.txt;", _ss_prev, "->", len(ss_valid))
    if _os_ss.path.exists(_ss_marker):
        _os_ss.remove(_ss_marker)
    named = [f"{l[:-1] if l.endswith('/') and '@' not in l else l}#wbnet-ss-{i+1}" for i, l in enumerate(ss_valid)]
    open("ss.txt", "w").write("\n".join(named) + "\n")
    print("ss valid nodes:", len(named))
else:
    print("ss valid nodes too few, keeping previous ss.txt:", len(ss_valid))

import os as _os
for _f in ('sub.txt', 'ru.txt', 'radar.txt', 'ss.txt'):
    _ls = [l.strip() for l in open(_f) if l.strip()] if _os.path.exists(_f) else []
    print('verify', _f, len(_ls), 'unique', len(set(_ls)), 'dup', len(_ls) - len(set(_ls)))
_ss = open('ss.txt').read()
print('verify ss vless', _ss.count('vless://'), 'reality', _ss.count('security=reality'), 'ss-lines', sum(1 for l in _ss.splitlines() if l.startswith('ss://')))
_sub = open('sub.txt').read().splitlines()
print('verify sub bad-ipv6', sum(1 for l in _sub if re.match(r'vless://[^@/]+@(?!\[)[^/?#]*:[^/?#]*:', l)))
# --- split main sub into parts of at most 2500 nodes ---
import os as _os_split, yaml as _yaml_split
_split_lines = [l.strip() for l in open('sub.txt') if l.strip()]
_split_doc = _yaml_split.safe_load(open('wbnet.yaml'))
_split_proxies = (_split_doc or {}).get('proxies', [])
_parts = (_split_lines[i:i+2500] for i in range(0, len(_split_lines), 2500))
_part_count = 0
for _part_count, _chunk in enumerate(_parts, 1):
    open(f'sub{_part_count}.txt', 'w').write('\n'.join(_chunk) + '\n')
    _pchunk = _split_proxies[(_part_count-1)*2500:_part_count*2500]
    _names = [p['name'] for p in _pchunk]
    _doc = dict(_split_doc)
    _doc['proxies'] = _pchunk
    _doc['proxy-groups'] = [
        {'name': 'AUTO', 'type': 'url-test', 'url': 'http://www.gstatic.com/generate_204',
         'interval': 300, 'tolerance': 50, 'proxies': _names},
        {'name': 'SELECT', 'type': 'select', 'proxies': ['AUTO'] + _names}]
    _yaml_split.safe_dump(_doc, open(f'wbnet{_part_count}.yaml', 'w'),
                          allow_unicode=True, sort_keys=False, width=200)
    print(f'main part {_part_count}: {len(_chunk)} nodes')
for _stale in range(_part_count + 1, 11):
    for _f in (f'sub{_stale}.txt', f'wbnet{_stale}.yaml', f'sub{_stale}.json'):
        if _os_split.path.exists(_f):
            _os_split.remove(_f)

# --- protocol category subs, max 2500 each ---
import json as _json_cat
_cats = {'vmess': [], 'ws-grpc': [], 'trojan-ss': [], 'hysteria2': []}
_cat_seen = {k: set() for k in _cats}
def _cat_add(cat, line):
    key = line.split('#')[0]
    if key in _cat_seen[cat] or len(_cats[cat]) >= 2500:
        return
    _cat_seen[cat].add(key)
    _cats[cat].append(line)
for _data in datas:
    if not _data:
        continue
    _text = _data.decode('utf-8', 'ignore')
    if '://' not in _text[:2000]:
        try:
            _text = base64.b64decode(re.sub(r'\s', '', _text) + '==').decode('utf-8', 'ignore')
        except Exception:
            continue
    for _line in _text.splitlines()[:1000]:
        _line = _line.strip()
        _low = _line.lower()
        try:
            if _low.startswith('vmess://'):
                _cfg = _json_cat.loads(base64.b64decode(_line[8:] + '==').decode('utf-8', 'ignore'))
                if _cfg.get('add') and _cfg.get('id') and int(_cfg.get('port', 0)):
                    _cat_add('vmess', _line)
            elif _low.startswith('vless://') and 'security=reality' not in _low and re.search(r'[?&]type=(ws|grpc|xhttp|splithttp)', _low):
                _u = urlparse(_line)
                if _u.hostname and _u.username:
                    _cat_add('ws-grpc', _line)
            elif _low.startswith('trojan://'):
                _u = urlparse(_line)
                if _u.hostname and _u.username:
                    _cat_add('trojan-ss', _line)
            elif _low.startswith(('hysteria2://', 'hy2://')):
                _u = urlparse(_line)
                if _u.hostname:
                    _cat_add('hysteria2', _line)
        except Exception:
            pass
try:
    for _line in open('ss.txt'):
        _line = _line.strip()
        if _line:
            _cat_add('trojan-ss', _line)
        if len(_cats['trojan-ss']) >= 2500:
            break
except Exception:
    pass
for _cat, _lines in _cats.items():
    _named = []
    for _i, _line in enumerate(_lines, 1):
        if _cat == 'vmess':
            try:
                _cfg = _json_cat.loads(base64.b64decode(_line[8:] + '==').decode('utf-8', 'ignore'))
                _cfg['ps'] = f'wbnet-vmess-{_i}'
                _named.append('vmess://' + base64.b64encode(_json_cat.dumps(_cfg).encode()).decode())
                continue
            except Exception:
                pass
        _base = _line.split('#')[0]
        _named.append(f"{_base}#wbnet-{_cat}-{_i}")
    open(f'{_cat}.txt', 'w').write('\n'.join(_named) + ('\n' if _named else ''))
    print(f'category {_cat}: {len(_named)} nodes')
