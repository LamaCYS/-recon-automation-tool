# 🛡️ Recon Automation Tool

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.12+-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.12+">
  <img src="https://img.shields.io/badge/Flask-3.0-000000?style=flat-square&logo=flask&logoColor=white" alt="Flask 3.0">
  <img src="https://img.shields.io/badge/Bootstrap-5.3-7952B3?style=flat-square&logo=bootstrap&logoColor=white" alt="Bootstrap 5.3">
  <img src="https://img.shields.io/badge/License-MIT-green?style=flat-square" alt="MIT License">
  <img src="https://img.shields.io/badge/CI-GitHub%20Actions-2088FF?style=flat-square&logo=githubactions&logoColor=white" alt="CI">
</p>

<p align="center">
  أداة احترافية لأتمتة مرحلة الاستطلاع (Reconnaissance) لتطبيقات الويب — مبنية بلغة Python وFlask، لأغراض تعليمية واختبار الأنظمة المصرح بها فقط.
</p>

---

## 📖 نظرة عامة | Overview

**Recon Automation Tool** هي أداة ويب تجمع أهم عمليات الاستطلاع السلبي والنشط الخفيف
(Reconnaissance) التي تُستخدم في المراحل الأولى من اختبار اختراق تطبيقات الويب،
وتعرضها في واجهة حديثة واحدة، مع إمكانية تصدير النتائج بصيغ متعددة (JSON, CSV, PDF).

بُنيت الأداة كمشروع تعليمي ضمن مسار الأمن السيبراني، وتُظهر تطبيقًا عمليًا لمبادئ
هندسة البرمجيات النظيفة: فصل الطبقات (Routes / Services / Utils)، معالجة الأخطاء،
التحقق من المدخلات، والتسجيل (Logging).

> ⚠️ **تنويه هام**: هذه الأداة مخصصة **حصريًا** للاستخدام التعليمي واختبار الأنظمة التي
> تملك تصريحًا كتابيًا صريحًا لفحصها. راجع قسم [Disclaimer](#-إخلاء-المسؤولية--disclaimer) أدناه.

---

## ✨ المميزات | Features

| الوحدة | الوصف |
|---|---|
| 🔎 **WHOIS Lookup** | بيانات تسجيل النطاق، المالك، تواريخ الإنشاء/الانتهاء، خوادم الأسماء |
| 🌐 **DNS Lookup** | سجلات A, AAAA, MX, NS, TXT, CNAME, SOA |
| 📡 **HTTP Headers** | رؤوس الاستجابة، Server header، سلسلة إعادة التوجيه (Redirects) |
| 🔒 **SSL Certificate Info** | المُصدر، الصلاحية، Subject Alternative Names، بروتوكول TLS |
| 🧩 **Technology Detection** | اكتشاف CMS وFrameworks والمكتبات (WordPress, React, Nginx...) |
| 🤖 **robots.txt** | استخراج قواعد الزحف المعلنة |
| 📄 **security.txt** | استخراج معلومات الإبلاغ الأمني وفق [RFC 9116](https://www.rfc-editor.org/rfc/rfc9116) |
| 📁 **Directory Discovery** *(اختياري)* | فحص قائمة مسارات شائعة محدودة، بمعدل طلبات منخفض |
| 🕸️ **Subdomain Enumeration** | اكتشاف نطاقات فرعية سلبيًا عبر Certificate Transparency (crt.sh) |
| 💾 **Export** | تصدير كل نتيجة إلى JSON / CSV / PDF بضغطة زر |
| 🕘 **History Log** | سجل كامل لجميع عمليات الفحص السابقة قابل للاستعراض |

**من ناحية الجودة الهندسية:**
- ✅ Type Hints في جميع الدوال
- ✅ التزام بمعايير PEP8 (مُتحقق منه عبر flake8)
- ✅ تنسيق موحّد عبر black وisort
- ✅ فصل واضح بين Routes وServices وUtils
- ✅ Logging منظم (Console + Rotating File)
- ✅ Error Handling معزول لكل وحدة استطلاع (فشل وحدة لا يوقف باقي الفحص)
- ✅ Input Validation صارم (رفض localhost/private IPs تلقائيًا)
- ✅ اختبارات وحدة وتكامل عبر pytest (19 اختبار)
- ✅ CI/CD عبر GitHub Actions (lint + format check + tests)

---

## 📸 لقطات شاشة | Screenshots

> *(أضف لقطات الشاشة الخاصة بك هنا بعد التشغيل المحلي)*

| الصفحة الرئيسية | صفحة النتائج |
|---|---|
| `docs/screenshots/home.png` | `docs/screenshots/results.png` |

| صفحة السجل | صفحة التوثيق |
|---|---|
| `docs/screenshots/history.png` | `docs/screenshots/documentation.png` |

---

## 🚀 التثبيت | Installation

### المتطلبات الأساسية
- Python 3.12 أو أحدث
- pip

### الخطوات

```bash
# 1. استنساخ المستودع
git clone https://github.com/<your-username>/recon-automation-tool.git
cd recon-automation-tool

# 2. إنشاء بيئة افتراضية
python3 -m venv venv
source venv/bin/activate      # على Linux/macOS
venv\Scripts\activate         # على Windows

# 3. تثبيت المتطلبات
pip install -r requirements.txt

# 4. (اختياري) نسخ ملف البيئة
cp .env.example .env
```

---

## ▶️ طريقة التشغيل | Running the App

```bash
python app.py
```

ثم افتح المتصفح على:

```
http://127.0.0.1:5000
```

للتشغيل في بيئة إنتاج باستخدام Gunicorn:

```bash
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

---

## 🧪 تشغيل الاختبارات | Running Tests

```bash
pip install -r requirements-dev.txt
pytest
```

فحص جودة الكود محليًا (نفس فحوصات CI):

```bash
flake8 .
black --check .
isort --check-only .
```

---

## 💡 أمثلة استخدام | Usage Examples

1. من الصفحة الرئيسية، أدخل نطاقًا مثل `example.com` أو رابطًا كاملًا `https://example.com`.
2. فعّل خيار **Directory Discovery** إن رغبت بفحص مسارات شائعة إضافية.
3. اضغط **بدء الفحص** — سيتم تنفيذ جميع وحدات الاستطلاع بالتوازي المنطقي وعرض النتائج.
4. من صفحة النتائج، يمكنك تنزيل التقرير كـ **JSON** أو **CSV** أو **PDF**.
5. استعرض جميع عمليات الفحص السابقة من صفحة **السجل** (`/history`).

### الوصول البرمجي (API)

```bash
curl http://127.0.0.1:5000/api/scan/<scan_id>
```

---

## 🏗️ بنية المشروع | Project Structure

```
recon-automation-tool/
├── app.py                     # نقطة الدخول الرئيسية (Application Factory)
├── config.py                  # إعدادات التطبيق (Config classes)
├── requirements.txt           # متطلبات التشغيل
├── requirements-dev.txt       # متطلبات التطوير (pytest, flake8, black, isort)
├── pyproject.toml             # إعدادات black/isort
├── setup.cfg                  # إعدادات flake8
├── pytest.ini                 # إعدادات pytest
├── .env.example                # مثال لمتغيرات البيئة
├── .gitignore
├── LICENSE                    # رخصة MIT
├── README.md
│
├── routes/                    # Flask Blueprints
│   ├── main_routes.py          # الصفحة الرئيسية / About / Documentation
│   └── scan_routes.py          # بدء الفحص / النتائج / السجل / التنزيل / API
│
├── services/                  # منطق العمل (Recon Modules)
│   ├── whois_service.py
│   ├── dns_service.py
│   ├── http_service.py         # Headers, robots.txt, security.txt, Tech Detection
│   ├── ssl_service.py
│   ├── subdomain_service.py    # Certificate Transparency (crt.sh)
│   ├── directory_service.py    # Directory Discovery (اختياري)
│   ├── recon_orchestrator.py   # ينسّق تنفيذ جميع الوحدات
│   └── report_service.py       # حفظ JSON / تصدير PDF-CSV / السجل
│
├── utils/
│   ├── validators.py           # التحقق من صحة Domain/URL
│   └── logger.py               # إعداد Logging
│
├── templates/                 # Jinja2 + Bootstrap 5
│   ├── base.html
│   ├── index.html
│   ├── results.html
│   ├── history.html
│   ├── about.html
│   ├── documentation.html
│   └── errors/ (404.html, 500.html)
│
├── static/
│   ├── css/style.css           # تصميم داكن بطابع Cyber
│   └── js/main.js
│
├── reports/                   # تقارير JSON/PDF/CSV المُولّدة (مُتجاهل في git)
├── data/                      # سجل العمليات (history.json)
├── tests/                     # اختبارات pytest
│   ├── test_validators.py
│   └── test_routes.py
├── docs/                      # لقطات شاشة وتوثيق إضافي
└── .github/
    ├── workflows/ci.yml        # GitHub Actions (lint + test)
    └── dependabot.yml          # تحديث تلقائي للمتطلبات
```

---

## 🛠️ التقنيات المستخدمة | Tech Stack

- **Backend**: Python 3.12+, Flask 3
- **Frontend**: Bootstrap 5.3 (RTL), Bootstrap Icons, Jinja2
- **Recon Libraries**: `python-whois`, `dnspython`, `requests`, `beautifulsoup4`
- **Reporting**: `reportlab` (PDF), built-in `csv`/`json`
- **Testing/Quality**: `pytest`, `flake8`, `black`, `isort`
- **CI/CD**: GitHub Actions, Dependabot

---

## ⚖️ إخلاء المسؤولية | Disclaimer

هذه الأداة **مخصصة حصريًا للأغراض التعليمية واختبار الأنظمة التي يملك المستخدم تصريحًا
كتابيًا صريحًا لفحصها** (Authorized Penetration Testing / Bug Bounty ضمن النطاق المصرح به).

- لا يتحمل المطوّر أي مسؤولية عن أي استخدام غير قانوني أو غير مصرح به لهذه الأداة.
- استخدام هذه الأداة ضد أنظمة لا تملك إذنًا صريحًا لفحصها **يُعد مخالفة قانونية** في
  معظم الدول ويقع كامل المسؤولية القانونية على المستخدم.
- تعتمد ميزة Subdomain Enumeration على مصادر سلبية فقط (Certificate Transparency)
  ولا تُنفّذ أي Brute-force مباشر ضد خوادم DNS الخاصة بالهدف.
- ميزة Directory Discovery اختيارية (Opt-in) ومحدودة بقائمة مسارات صغيرة ومعدل طلبات منخفض.

**This tool is provided "as is" for educational purposes and authorized security
testing only. Any unauthorized use against systems you do not have explicit
permission to test is illegal and solely the user's responsibility.**

---

## 📄 الترخيص | License

هذا المشروع مرخّص بموجب [رخصة MIT](LICENSE).

---

<p align="center">صُنع بـ ❤️ لأغراض تعليمية في مجال الأمن السيبراني</p>
