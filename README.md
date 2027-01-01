# wbnet-sub

## [one-click import page](https://muse.ai/s/sbhy-wbnet-xml7jxjxmxzxxwxtxe/r8iK1AnFLoG3DRwqI7SHYckqE-kUDdKJXLu6_O3yAP4)

## درباره

این مخزن، سابسکریپشن خودکار و به‌روزشوندهٔ VLESS Reality از VPN CLUB است که هر ۶ ساعت از منبع‌های زیادی به‌روزرسانی می‌شود و فقط نودهای معتبر Reality در آن نگه داشته می‌شوند تا دسترسی آزاد و بدون محدودیت به اینترنت داشته باشید.

کانال تلگرام: [@wbnet](https://t.me/wbnet)

سابسکریپشن خودکار VLESS Reality برای VPN CLUB | @wbnet

هر ۶ ساعت از منبع‌های داخل `subs.txt` خوانده می‌شود و فقط نودهای معتبر
VLESS Reality نگه داشته می‌شوند.

- `sub.txt` — لینک‌های vless برای ZedSecure و کلاینت‌های Xray
- `wbnet.yaml` — کانفیگ Mihomo برای FlClash و keqdroid

## این مخزن چطور کار می‌کند؟

هر ۶ ساعت، GitHub Actions اسکریپت `build.py` را اجرا می‌کند؛ این اسکریپت کانفیگ‌ها را از منبع‌های عمومی جمع‌آوری می‌کند، موارد تکراری را حذف می‌کند و آن‌ها را بر اساس پروتکل دسته‌بندی می‌کند:

- **VLESS Reality** — ساب اصلی؛ حداکثر ۲۵۰۰ کانفیگ در هر بخش (part) قرار می‌گیرد.
- **VMess**
- **VLESS WS/gRPC**
- **Trojan + Shadowsocks**
- **Shadowsocks**
- **Hysteria2**
- **wbnet-radar** — از منبع NodesRadar
- **wbnet-ru** — از منبع روسی

بعد از آن، `test_filter.py` زنده بودن هر سرور را با یک اتصال سبک TCP بررسی می‌کند و سرورهای مرده را حذف می‌کند. Hysteria2 بر پایهٔ UDP است، پس با TCP تست نمی‌شود. توجه کنید که زنده بودن یک سرور، سرعت یا پایداری آن را روی هر اپراتور یا در هر کشوری تضمین نمی‌کند.

خروجی‌ها در هر اجرا با subconverter-ng از نو ساخته می‌شوند: فایل‌های `txt` برای کلاینت‌های Xray، فایل‌های `yaml` برای Mihomo/FlClash و فایل‌های `json` برای sing-box.

برای ایمپورت یک‌کلیکی می‌توانید از این صفحه استفاده کنید: [صفحهٔ ایمپورت یک‌کلیکی](https://muse.ai/s/sbhy-wbnet-xml7jxjxmxzxxwxtxe/r8iK1AnFLoG3DRwqI7SHYckqE-kUDdKJXLu6_O3yAP4)

> ⚠️ هشدار: این‌ها کانفیگ‌های عمومی و رایگان‌اند؛ برای بانکداری و حساب‌های حساس از آن‌ها استفاده نکنید. برای دریافت تازه‌ترین سرورها، سابسکریپشن را در کلاینت خود رفرش (به‌روزرسانی) کنید.

VPN CLUB | @wbnet

## Subscription links

- **ZedSecure, v2rayNG, v2rayN, Hiddify, Streisand and other Xray clients:** https://raw.githubusercontent.com/wbnetpremium/wbnet-sub/main/sub.txt
- **keqdroid / FlClash (mihomo):** https://raw.githubusercontent.com/wbnetpremium/wbnet-sub/main/wbnet.yaml
- **sing-box (NekoBox, SFA, Streisand):** https://raw.githubusercontent.com/wbnetpremium/wbnet-sub/main/wbnet.json
- **VLESS Reality part 1:** https://raw.githubusercontent.com/wbnetpremium/wbnet-sub/main/wbnet-reality-1.txt
- **VLESS Reality part 2:** https://raw.githubusercontent.com/wbnetpremium/wbnet-sub/main/wbnet-reality-2.txt
- **VLESS Reality part 3:** https://raw.githubusercontent.com/wbnetpremium/wbnet-sub/main/wbnet-reality-3.txt
- **VLESS Reality part 4:** https://raw.githubusercontent.com/wbnetpremium/wbnet-sub/main/wbnet-reality-4.txt
- **VLESS Reality part 5:** https://raw.githubusercontent.com/wbnetpremium/wbnet-sub/main/wbnet-reality-5.txt
- **VLESS Reality part 6:** https://raw.githubusercontent.com/wbnetpremium/wbnet-sub/main/wbnet-reality-6.txt
- **VLESS Reality part 7:** https://raw.githubusercontent.com/wbnetpremium/wbnet-sub/main/wbnet-reality-7.txt
- **VLESS Reality part 8:** https://raw.githubusercontent.com/wbnetpremium/wbnet-sub/main/wbnet-reality-8.txt
- **VMess:** https://raw.githubusercontent.com/wbnetpremium/wbnet-sub/main/wbnet-vmess.txt
- **VLESS WS / gRPC:** https://raw.githubusercontent.com/wbnetpremium/wbnet-sub/main/wbnet-vless-ws.txt
- **Trojan + Shadowsocks:** https://raw.githubusercontent.com/wbnetpremium/wbnet-sub/main/wbnet-trojan-ss.txt
- **Hysteria2:** https://raw.githubusercontent.com/wbnetpremium/wbnet-sub/main/wbnet-hysteria2.txt
- **Shadowsocks:** https://raw.githubusercontent.com/wbnetpremium/wbnet-sub/main/wbnet-ss.txt
- **wbnet-radar (NodesRadar, all protocols):** https://raw.githubusercontent.com/wbnetpremium/wbnet-sub/main/wbnet-radar.txt
- **wbnet-ru (Russian source):** https://raw.githubusercontent.com/wbnetpremium/wbnet-sub/main/wbnet-ru.txt
- **wbnet-mix (mixed, top 1000):** https://raw.githubusercontent.com/wbnetpremium/wbnet-sub/main/wbnet-mix.txt

## Mihomo / FlClash

- **wbnet (Reality):** https://raw.githubusercontent.com/wbnetpremium/wbnet-sub/main/wbnet.yaml
- **wbnet-reality-1:** https://raw.githubusercontent.com/wbnetpremium/wbnet-sub/main/wbnet-reality-1.yaml
- **wbnet-reality-2:** https://raw.githubusercontent.com/wbnetpremium/wbnet-sub/main/wbnet-reality-2.yaml
- **wbnet-reality-3:** https://raw.githubusercontent.com/wbnetpremium/wbnet-sub/main/wbnet-reality-3.yaml
- **wbnet-reality-4:** https://raw.githubusercontent.com/wbnetpremium/wbnet-sub/main/wbnet-reality-4.yaml
- **wbnet-reality-5:** https://raw.githubusercontent.com/wbnetpremium/wbnet-sub/main/wbnet-reality-5.yaml
- **wbnet-reality-6:** https://raw.githubusercontent.com/wbnetpremium/wbnet-sub/main/wbnet-reality-6.yaml
- **wbnet-reality-7:** https://raw.githubusercontent.com/wbnetpremium/wbnet-sub/main/wbnet-reality-7.yaml
- **wbnet-reality-8:** https://raw.githubusercontent.com/wbnetpremium/wbnet-sub/main/wbnet-reality-8.yaml
- **wbnet-vmess:** https://raw.githubusercontent.com/wbnetpremium/wbnet-sub/main/wbnet-vmess.yaml
- **wbnet-vless-ws:** https://raw.githubusercontent.com/wbnetpremium/wbnet-sub/main/wbnet-vless-ws.yaml
- **wbnet-trojan-ss:** https://raw.githubusercontent.com/wbnetpremium/wbnet-sub/main/wbnet-trojan-ss.yaml
- **wbnet-hysteria2:** https://raw.githubusercontent.com/wbnetpremium/wbnet-sub/main/wbnet-hysteria2.yaml
- **wbnet-ss:** https://raw.githubusercontent.com/wbnetpremium/wbnet-sub/main/wbnet-ss.yaml
- **wbnet-radar:** https://raw.githubusercontent.com/wbnetpremium/wbnet-sub/main/wbnet-radar.yaml
- **wbnet-ru:** https://raw.githubusercontent.com/wbnetpremium/wbnet-sub/main/wbnet-ru.yaml
- **wbnet-mix:** https://raw.githubusercontent.com/wbnetpremium/wbnet-sub/main/wbnet-mix.yaml

## sing-box

- **wbnet (Reality):** https://raw.githubusercontent.com/wbnetpremium/wbnet-sub/main/wbnet.json
- **wbnet-vmess:** https://raw.githubusercontent.com/wbnetpremium/wbnet-sub/main/wbnet-vmess.json
- **wbnet-vless-ws:** https://raw.githubusercontent.com/wbnetpremium/wbnet-sub/main/wbnet-vless-ws.json
- **wbnet-trojan-ss:** https://raw.githubusercontent.com/wbnetpremium/wbnet-sub/main/wbnet-trojan-ss.json
- **wbnet-hysteria2:** https://raw.githubusercontent.com/wbnetpremium/wbnet-sub/main/wbnet-hysteria2.json
- **wbnet-ss:** https://raw.githubusercontent.com/wbnetpremium/wbnet-sub/main/wbnet-ss.json
- **wbnet-radar:** https://raw.githubusercontent.com/wbnetpremium/wbnet-sub/main/wbnet-radar.json
- **wbnet-ru:** https://raw.githubusercontent.com/wbnetpremium/wbnet-sub/main/wbnet-ru.json
- **wbnet-mix:** https://raw.githubusercontent.com/wbnetpremium/wbnet-sub/main/wbnet-mix.json
