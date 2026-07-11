# المساهمة في المشروع | Contributing

شكرًا لاهتمامك بالمساهمة في **Recon Automation Tool**! 🎉

## خطوات المساهمة

1. Fork المستودع.
2. أنشئ فرعًا جديدًا: `git checkout -b feature/amazing-feature`.
3. تأكد من التزام الكود بمعايير الجودة:
   ```bash
   pip install -r requirements-dev.txt
   black .
   isort .
   flake8 .
   pytest
   ```
4. اكتب رسالة Commit واضحة (اتبع [Conventional Commits](https://www.conventionalcommits.org/)):
   `feat: add XYZ module`, `fix: handle timeout in WHOIS lookup`, إلخ.
5. افتح Pull Request مع وصف واضح للتغيير.

## قواعد أساسية

- لا تُضِف أي وظيفة استغلال (Exploitation) فعلي — هذه أداة استطلاع (Recon) فقط.
- أي وظيفة جديدة تلامس الشبكة يجب أن تحترم `REQUEST_TIMEOUT` وتتعامل مع الأخطاء بأمان.
- أضف اختبارات لأي منطق جديد في `tests/`.
