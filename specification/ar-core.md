# سجلّ النواة

سجلّ واحد، وخانة واحدة لكل قيمة قياسية في Unicode. تحفظ النواة الكتابة، وتضع علامات على حدودها، وتترك خانة في كل موضع. ولا تُسنِد قراءةً لأي علامة.

> Я

يشغل هذا الحرف السيريلي بايتين في UTF-8، ويقابله مقدار قياسي واحد في Unicode ووحدة ترميز واحدة في UTF-16. في عبارة «تحفظ النواة الكتابة» تعلّمنا كل كلمة، بما فيها «تحفظ». كتابة «تحفظ» لا تنفّذ عملية الحفظ. وينطبق ذلك على كل كلمة في هذا الشرح، بما فيها «تعلّمنا» و«beforeword».

إذا نسخت TRUTH بوصفها جزءًا من سطر، بقيت الحروف الخمسة في النسخة. وإذا مرّرت TRUTH بوصفها العمليّة المطلوبة، أعاد الحارس HALT. والتهجئة تبقى كما هي. والذي يتغيّر هو خانة الإدخال.

## التشغيل محليًا

[نزّل النواة والاختبارات](https://beforeword.xyz/protocol/files/beforeword-core-2-25.zip) · [المواصفة التقنية](https://beforeword.xyz/protocol/ar/core/specification/)

استخرج الحزمة. ومن جذرها، شغّل المثال ومجموعة اختبارات المطابقة باستخدام Node.js 18 أو أحدث. لا يحتاج أيّ من الأمرين إلى تثبيت حزمة أو إلى اتصال بالشبكة.

~~~sh
node examples/quickstart.mjs
node check.mjs
~~~

استخدم Node.js 24 لتشغيل مجموعات الاختبار الأصلية أيضًا.

~~~sh
node check.mjs --full
~~~

## علامة واحدة، وثلاث خرائط

احفظ هذا المثال باسم run.mjs بجانب المجلد dist ثم شغّل node run.mjs.

~~~js
import { beforeword, structureOnly, compactStructure, restore }
  from './dist/record.js'

const input = new TextEncoder().encode('Я')
const record = beforeword(input)
console.log(record.cells[0])
console.log(structureOnly(input).cells[0])
console.log(compactStructure(input).widths)
console.log(restore(record))
~~~

تأتي الخانة الأولى على هذا الشكل.

~~~json
{"id":0,"value":"Я","codePoint":"U+042F","byteStart":0,"byteEnd":2,"utf16Start":0,"utf16End":1}
~~~

تحذف خريطة الإحداثيات الحرف ونقطة الرمز. وتُرجِع الخريطة المختصرة السلسلة «2». والبايتات المستعادة هي 208 و175. لا يمكن لعرضٍ أن يخبرك أيَّ حرفٍ كُتب. وقد يستخدم الحرف المعروض عدة خانات.

## عمليات قابلة للعكس

يمكن لوحدة منفصلة أن تُخفي نطاقًا محددًا، أو تترك خانة، أو تتراجع عن تحرير، أو تستعيد الإدخال بعد حفظ جلسة. وهي تطبّق العملية المزوَّدة. ولا تختار النواة كلمة للقارئ أبدًا. وتحتفظ الجلسة المحفوظة بالأصل، بما في ذلك أي نص مخفي.

## النطاق

لا تستخدم النواة قاموسًا ولا تستثني أي كلمة. تحافظ على حالة الأحرف ولا تطبّق تسوية Unicode ولا ترسل طلبات عبر الشبكة. يتضمّن السجلّ الكامل النصّ الأصلي. وإذا أُعيد إدخال ناتج النواة في صورة نصّ، عالجت حروف RECORD_ONLY وNONE وfinalMeaningAllowed كما تعالج حروف كلمة «قاعدة».

[مخطط JSON](https://beforeword.xyz/protocol/files/schema.json) · [100 حالة اختبار](https://beforeword.xyz/protocol/files/vectors.json) · [الاختبارات](https://beforeword.xyz/protocol/ar/tests/)
