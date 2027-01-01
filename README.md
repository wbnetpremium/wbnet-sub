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
