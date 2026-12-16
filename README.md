# King Brokers — GitHub Pages

نسخة ثابتة بدون Node.js أو سيرفر. صفحة التقويم تستخدم TradingView، والأخبار تُحدّث بواسطة GitHub Actions كل 15 دقيقة.

## النشر
1. ارفع كل محتويات هذا المجلد إلى جذر مستودع `king-brokers-news` على فرع `main` (بما فيها مجلد `.github`).
2. من Settings → Pages اختر Deploy from a branch ثم `main` و`/ (root)` ثم Save.
3. من Actions شغّل `Update King Brokers news` مرة يدويًا عبر Run workflow. بعد ذلك يعمل التحديث المجدول تلقائيًا.
4. رابط الموقع يكون عادة: `https://kingbrokers3-lab.github.io/king-brokers-news/`.

## تخصيص مصادر الذهب
يمكن إضافة متغير مستودع باسم `GOLD_FEEDS` في Settings → Secrets and variables → Actions → Variables. ضع روابط RSS مفصولة بفواصل. ويمكن تخصيص `FED_FEEDS` بالطريقة نفسها.

ملاحظة: GitHub Actions المجدول قد يتأخر أحيانًا، وTradingView والأخبار يحتاجان اتصال إنترنت. لا توجد بيانات حسابات أو تسجيل دخول في هذه النسخة.
