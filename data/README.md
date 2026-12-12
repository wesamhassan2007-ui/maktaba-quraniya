# نصوص المكتبة

ملفات JSON تُحمَّل عند الحاجة فقط (لا تُثقل فتح التطبيق)، وتُبنى بالأداة `tools/build-data.py`.

| الملف | الكتاب | المصدر الرقمي |
|---|---|---|
| `mafatih/*.json` | مفاتيح الجنان، الشيخ عباس القمي | [OpenShiaLib/mafatih-al-jinan](https://github.com/OpenShiaLib/mafatih-al-jinan) |
| `sahifa.json` | الصحيفة السجادية الكاملة | [OpenShiaLib/al-sahifa-al-sajjadiya](https://github.com/OpenShiaLib/al-sahifa-al-sajjadiya) |
| `shubbar/*.json` | تفسير القرآن الكريم، السيد عبد الله شُبّر | [alialrikabi313/anwarsajadia](https://github.com/alialrikabi313/anwarsajadia) (`assets/quran/tafsir_shubbar.json`، commit bb5f7db)، يُبنى بالأداة `tools/build-shubbar.py` |
| `nahj.json` | نهج البلاغة (قصار الحكم والوصيتان ٣١ و٤٧) | [OpenShiaLib/nahj-al-balagha](https://github.com/OpenShiaLib/nahj-al-balagha) |

الطبعات الأصلية من مركز القائمية للأبحاث الكمبيوترية في أصفهان (ghbook.ir)، وهي منشورة للنشر المجاني.
النص منقول كما هو، مع تعديلات إملائية آلية فقط (الكاف والياء الفارسيتان إلى العربيتين، وحذف أرقام الصفحات).
في نهج البلاغة حُذف التشكيل لأن تشكيل النسخة الرقمية مضطرب.

المناسبات الإضافية في التقويم منقولة من «مسار الشيعة» للشيخ المفيد ([OpenShiaLib/masar-al-shia](https://github.com/OpenShiaLib/masar-al-shia))، ونصّ المصدر محفوظ مع كل مناسبة.


## تفسير شُبّر

النسخة الرقمية المتاحة مقسّمة إلى عبارات وأرقام آياتها مضطربة في مواضع، فتُنسب كل عبارة إلى آيتها بمطابقتها مع نص المصحف. النص منقول كما هو، مع حذف أرقام الحواشي فقط.
في هذه النسخة نحو ٨٨٠ آية بلا تفسير (أغلبها في أواخر بعض السور القصيرة)، ويظهر تحتها «لا يتوفر تفسير شُبّر لهذه الآية». ونحو ٤٥٠ آية تفسيرها مذكور مع آية مجاورة، فيُعرض ذلك التفسير مع تنبيه.
