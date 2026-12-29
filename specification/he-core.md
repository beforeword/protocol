# ליבת הרישום

רשומה אחת, תא אחד לכל ערך סקלרי של Unicode. הגרעין משמר את הכתיבה, מסמן את גבולותיה ומשאיר משבצת בכל מיקום. הוא אינו מייחס שום קריאה לשום סימן.

> Я

האות הקירילית הזאת תופסת שני בתים ב־UTF-8 ומיוצגת בערך סקלרי אחד של Unicode וביחידת קוד אחת ב־UTF-16. בצירוף ״הגרעין משמר את הכתיבה״ למדנו כל מילה, גם את ״משמר״ ואת ״את״. כתיבת המילה ״משמר״ כשלעצמה אינה מבצעת את פעולת השימור. גם ״למדנו״, ״beforeword״ וכל מילה בהסבר הזה הן מילים שלמדנו.

העתק את TRUTH כחלק משורה וחמש האותיות נשארות בהעתק. העבר את TRUTH כפעולה המבוקשת והשומר מחזיר HALT. האיות נשאר זהה. שדה הקלט משתנה.

## הרצה מקומית

[הורדת הגרעין והבדיקות](https://beforeword.xyz/protocol/files/beforeword-core-2-25.zip) · [מפרט טכני](https://beforeword.xyz/protocol/he/core/specification/)

חלצו את הערכה. משורש הערכה, הריצו את הדוגמה ואת חבילת התאימות עם Node.js 18 או גרסה מאוחרת יותר. אף אחת מן הפקודות אינה דורשת התקנת חבילה או חיבור לרשת.

~~~sh
node examples/quickstart.mjs
node check.mjs
~~~

השתמשו ב־Node.js 24 כדי להריץ גם את חבילות הבדיקות המקוריות.

~~~sh
node check.mjs --full
~~~

## סימן אחד, 3 מפות

שמרו את הדוגמה הזאת בשם run.mjs לצד התיקייה dist והריצו node run.mjs.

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

לתא הראשון יש הצורה הבאה.

~~~json
{"id":0,"value":"Я","codePoint":"U+042F","byteStart":0,"byteEnd":2,"utf16Start":0,"utf16End":1}
~~~

מפת הקואורדינטות משמיטה את האות ואת ערך הקוד. המפה הדחוסה מחזירה את המחרוזת ״2״. הבתים ששוחזרו הם 208 ו־175. רוחב אינו יכול לומר לכם איזו אות נכתבה. אות מוצגת עשויה להשתמש בכמה תאים.

## פעולות הפיכות

מודול נפרד יכול להסתיר טווח נבחר, להשאיר משבצת, לבטל עריכה או לשחזר את הקלט לאחר שמושב נשמר. הוא מחיל את הפעולה שסופקה לו. הגרעין לעולם אינו בוחר מילה בשביל הקורא. מושב שמור שומר את המקור, לרבות כל טקסט מוסתר.

## תחום

הגרעין אינו משתמש במילון ואינו חורג מהכלל בשביל שום מילה. הוא שומר על ההבחנה בין אותיות גדולות לקטנות, אינו מבצע נרמול Unicode ואינו שולח בקשות ברשת. הרשומה המלאה כוללת את הטקסט המקורי. אם מזינים את הפלט שלו בחזרה כטקסט, הגרעין מטפל באותיות של RECORD_ONLY, של NONE ושל finalMeaningAllowed כמו באותיות של ״כלל״.

[סכמת JSON](https://beforeword.xyz/protocol/files/schema.json) · [100 מקרי בדיקה](https://beforeword.xyz/protocol/files/vectors.json) · [בדיקות](https://beforeword.xyz/protocol/he/tests/)
