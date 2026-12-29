# إزاي ننشر نسخة جديدة من أدواتي

كل نسخة بتتنشر كـ **GitHub Release**، والـ APK بيبقى ملف مرفق معاه. صفحة التحميل بتقرأ الإصدارات لوحدها، فمش محتاج تعدّل الصفحة.

## الطريقة السريعة (سطر واحد)

```bash
GH_TOKEN=<التوكن> ./publish-release.sh /downloads/adawaty-2.2.171.apk "اللي اتغير في النسخة"
```

السكربت بيحسب الحجم والـ SHA-256، يعمل الإصدار بوسم `v2.2.171`، يرفع الـ APK، ويطبع لينك التحميل المباشر.

## الطريقة اليدوية (لو مفيش سكربت)

1. اعمل release جديد:
   `POST https://api.github.com/repos/AdawatyApp/adawaty/releases`
   ```json
   {"tag_name":"v2.2.171","name":"أدواتي 2.2.171","body":"ملاحظات الإصدار\n\nSHA-256: <64 حرف>"}
   ```
2. ارفع الملف على نفس الإصدار:
   `POST https://uploads.github.com/repos/AdawatyApp/adawaty/releases/<id>/assets?name=adawaty-2.2.171.apk`
   بالهيدر `Content-Type: application/vnd.android.package-archive` والملف في `--data-binary @file`.

## قواعد مهمة

- اسم الملف لازم يكون بالشكل `adawaty-<رقم النسخة>.apk` عشان السكربت يستخرج رقم النسخة من الاسم.
- حط سطر `SHA-256: <64 حرف>` في وصف الإصدار، الصفحة بتعرضه للتحميل اللي عايز يتأكد من الملف.
- ملفات الـ APK مش بتتحط في الريبو، بتتحط كـ release asset.
- أقصى حجم لملف واحد في الـ release: 2 جيجا.
- لو التوكن خلص (expired) اعمل واحد جديد بنفس الصلاحية (repo) وحدّثه في الخزنة.
