# هيكلية النظام | Architecture Overview

## تدفق تنفيذ الفحص (Scan Flow)

```
User (Browser)
   │  POST /scan  { target, include_directory_scan }
   ▼
routes/scan_routes.py :: start_scan()
   │  1) utils/validators.py :: validate_target()   → رفض المدخلات غير الصالحة
   │  2) services/recon_orchestrator.py :: run_full_recon()
   ▼
recon_orchestrator
   ├── services/whois_service.py
   ├── services/dns_service.py
   ├── services/http_service.py        (headers, robots.txt, security.txt, tech detection)
   ├── services/ssl_service.py
   ├── services/subdomain_service.py   (crt.sh - passive)
   └── services/directory_service.py   (اختياري)
   │
   ▼
services/report_service.py
   ├── save_json_report()   → reports/<scan_id>.json
   └── append_history()     → data/history.json
   │
   ▼
Redirect → /results/<scan_id>
```

## مبادئ التصميم

1. **العزل بين الطبقات**: `routes/` لا تحتوي على منطق استطلاع مباشرة، بل تستدعي `services/`.
2. **عزل الأخطاء لكل وحدة**: `_safe_run()` في `recon_orchestrator.py` يضمن أن فشل وحدة واحدة
   (مثل انتهاء مهلة WHOIS) لا يوقف باقي عمليات الفحص.
3. **الأمان أولًا**: `utils/validators.py` يرفض صراحةً عناوين `localhost` والشبكات الخاصة
   لتقليل مخاطر إساءة الاستخدام ضد بنية تحتية داخلية.
4. **سلبية افتراضيًا**: Subdomain Enumeration يعتمد على Certificate Transparency فقط
   (بدون أي طلبات مباشرة للهدف)، وDirectory Discovery معطّل افتراضيًا ويتطلب تفعيلًا صريحًا.
