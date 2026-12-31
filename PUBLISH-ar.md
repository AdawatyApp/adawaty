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

## حاجة مهمة: النسخة المحفوظة جوه الصفحة

الصفحة فيها نسخة «محفوظة» من رقم أحدث نسخة ولينك التحميل والـsha256، عشان زر التحميل يشتغل حتى لو GitHub API مش متاح للزائر (حد أقصى 60 طلب في الساعة لكل IP). السكربت `publish-release.sh` بيحدّث القيم دي لوحده بعد كل نشر عن طريق `update-page-version.py`. لو نشرت بطريقة يدوية، شغّل:

```bash
python3 update-page-version.py <التوكن> AdawatyApp/adawaty <رقم النسخة> <ملف الـAPK>
```

## version.json — اللي التطبيق بيقراه عشان يحدّث نفسه

كل نشر بيكتب كمان ملف `version.json` في جذر الموقع، بنفس بيانات الـAPK المرفوع بالظبط:

```json
{
  "versionName": "2.5.5",
  "versionCode": 211,
  "apkUrl": "https://github.com/AdawatyApp/adawaty/releases/download/v2.5.5/adawaty-2.5.5.apk",
  "sha256": "<بصمة الملف المرفوع>",
  "size": 52522988,
  "notes": "<سطر التغيير>"
}
```

اللينك: https://adawatyapp.github.io/adawaty/version.json

الأمر بقى بياخد رقم الـversionCode كوسيط تالت:

```bash
GH_TOKEN=<التوكن> ./publish-release.sh <ملف.apk> "<سطر التغيير>" <versionCode>
```

لو الـversionCode مش موجود، السكربت بيكتب باقي البيانات من غير ما يوقف.
