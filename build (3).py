#!/usr/bin/env python3
"""Fetch subscription sources, keep only valid VLESS Reality nodes,
write sub.txt (share links) and wbnet.yaml (mihomo)."""
import urllib.request, concurrent.futures, base64, re, uuid, os, sys
from urllib.parse import urlparse, parse_qs, unquote, quote, urlencode

import yaml

_env = os.environ.get('SUBS', '').strip()
urls = [l.strip() for l in _env.splitlines() if l.strip()] or \
       [l.strip() for l in open('subs.txt') if l.strip()]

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

KEEP_FIELDS = {'name','type','server','port','uuid','udp','tls','flow',
               'servername','client-fingerprint','network','ws-opts',
               'grpc-opts','xhttp-opts','reality-opts','skip-cert-verify','tfo'}
FINGERPRINTS = {'chrome','firefox','safari','ios','android','edge','360','qq','random'}

def add(p):
    if not isinstance(p, dict) or p.get('type') != 'vless':
        return
    ro = p.get('reality-opts') or {}
    if not isinstance(ro, dict):
        return
    pk = str(ro.get('public-key', '')).strip()
    if len(pk) != 43 or len(set(pk)) < 8:
        return
    sid = str(ro.get('short-id', '') or '').strip()
    # short-id must be empty or even-length hex, max 16 chars;
    # an invalid one can make mihomo reject the whole file
    if sid and (len(sid) > 16 or len(sid) % 2 or not re.fullmatch(r'[0-9a-fA-F]+', sid)):
        return
    flow = str(p.get('flow', '') or '').strip()
    if flow not in ('', 'xtls-rprx-vision'):
        return
    net = str(p.get('network', 'tcp') or 'tcp').strip().lower()
    if net == 'raw':
        net = 'tcp'
    if net not in ('tcp', 'ws', 'grpc', 'xhttp'):
        return
    try:
        raw = base64.urlsafe_b64decode(pk + '=')
        if len(raw) != 32:
            return
        uuid.UUID(str(p.get('uuid', '')))
        port = int(p.get('port', 0))
        server = str(p.get('server', '')).strip().strip('[]')
        if not 1 <= port <= 65535 or not server or ' ' in server:
            return
    except Exception:
        return
    key = (server, port, str(p['uuid']))
    if key in seen:
        return
    seen.add(key)
    p = {k: v for k, v in p.items() if k in KEEP_FIELDS}
    p['server'] = server
    p['port'] = port
    p['network'] = net
    p['reality-opts'] = {'public-key': pk, 'short-id': sid}
    if flow:
        p['flow'] = flow
    else:
        p.pop('flow', None)
    fp = str(p.get('client-fingerprint', 'chrome') or 'chrome').strip().lower()
    p['client-fingerprint'] = fp if fp in FINGERPRINTS else 'chrome'
    sni = str(p.get('servername', '') or '').strip()
    p['servername'] = sni if sni and ' ' not in sni else server
    # truncate the base name first so the unique suffix always survives;
    # duplicate names make mihomo reject the whole config
    # uniform branded names: wbnet-1, wbnet-2, ... (source names dropped)
    p['name'] = f"wbnet-{len(proxies)+1}"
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
        net = (q.get('type', 'tcp') or 'tcp').lower()
        if net not in ('tcp', 'raw', 'ws', 'grpc', 'xhttp', 'splithttp'):
            return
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
MIN_NODES = int(os.environ.get('MIN_NODES', '100'))
if len(proxies) < MIN_NODES:
    # sources failed this run: keep the previous sub.txt/wbnet.yaml untouched
    print(f'only {len(proxies)} nodes (< {MIN_NODES}); keeping previous files')
    sys.exit(1)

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
    host = f"[{x['server']}]" if ':' in str(x['server']) else x['server']
    lines.append(f"vless://{x['uuid']}@{host}:{x['port']}?{urlencode(q)}#{quote(x['name'])}")

open('sub.txt', 'w').write('\n'.join(lines) + '\n')

names = [p['name'] for p in proxies]
doc = {'mixed-port': 7890, 'allow-lan': False, 'mode': 'rule', 'log-level': 'info',
       'ipv6': True, 'unified-delay': True,
       'dns': {'enable': True, 'enhanced-mode': 'fake-ip',
               'fake-ip-range': '198.18.0.1/16', 'nameserver': ['1.1.1.1', '8.8.8.8']},
       'proxies': proxies,
       'proxy-groups': [
           {'name': 'AUTO', 'type': 'url-test',
            'url': 'http://www.gstatic.com/generate_204', 'interval': 600,
            'lazy': True, 'tolerance': 50, 'proxies': names},
           {'name': 'SELECT', 'type': 'select', 'proxies': ['AUTO'] + names}],
       'rules': ['GEOIP,IR,DIRECT', 'MATCH,SELECT']}
yaml.safe_dump(doc, open('wbnet.yaml', 'w'), allow_unicode=True, sort_keys=False, width=200)
