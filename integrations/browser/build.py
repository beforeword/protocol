"""Run python3 -IB build.py previous-public new-public. Only the two changed pages go to public/."""
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
OLD = Path(sys.argv[1])
NEW = Path(sys.argv[2])
CORE = HERE.parents[1] / 'core'

def code():
    def part(path):
        return (CORE / path).read_text().replace('export ', '')
    record = part('dist/record.js')
    reading = part('reading/index.mjs')
    # The closure admits only frozen argument objects created by the UI.
    # This replaces Node's Proxy detection, without accepting arbitrary objects.
    reading = re.sub(r'^import .*?;$', '', reading, flags=re.M)
    for old, new in [('isProxy(args)', '!uiCommands.has(args)'),
                     ('!d.value.isWellFormed()', '!scalarString(d.value)'),
                     ('typeof String.prototype.isWellFormed', 'typeof scalarString')]:
        if reading.count(old) != 1:
            raise ValueError('Unexpected Core revision')
        reading = reading.replace(old,new)
    body = """;(() => {
'use strict'
const uiCommands = new WeakSet()
function scalarString(s) {
  for (const c of s) {
    const n=c.codePointAt(0)
    if (n>=0xD800 && n<=0xDFFF) return false
  }
  return true
}
""" + record + '\n' + reading + '\n' + (HERE/'lab.js').read_text() + '\n})()'
    if 'node:' in body or '</script' in body:
        raise ValueError('Unsafe bundle')
    return body


def markup(ru):
    t = lambda en,rs: rs if ru else en
    title = t('Try it in your browser','Попробовать в браузере')
    ops=[('extract',t('Extract between delimiters','Извлечь между знаками')),('wrap',t('Wrap the text','Обрамить текст')),('replace',t('Replace a character','Заменить знак')),('count',t('Count a character','Посчитать вхождения знака')),('upper',t('Uppercase ASCII a–z','Заглавные буквы ASCII a–z')),('reverse',t('Reverse Unicode code points','Развернуть по кодовым точкам'))]
    choices=''.join(f'<option value="{op}">{name}</option>'for op,name in ops)
    def button(id,txt,css=''):
        return f'<button type="button" id="lab-{id}" class="{css}">{txt}</button>'
    def field(key, title, rows=2, value=''):
        return f'<label for="lab-{key}">{title}</label><textarea id="lab-{key}" rows="{rows}" spellcheck="false" autocapitalize="off" autocorrect="off" autocomplete="off" dir="auto">{value}</textarea>'
    def output(key, title):
        return f'''<div id="lab-{key}" class="lab-output" hidden><h3 tabindex="-1">{title}</h3>
<code dir="auto" translate="no"></code><div class="lab-sub"><span></span>{button(key+'-save',t('Save UTF-8','Скачать UTF-8'),'lab-text')}</div>
<details><summary>{t('Inspect bytes · Hex','Сверить байты · Hex')}</summary><pre tabindex="0"></pre></details></div>'''
    def file(key):
        return f'''<details class="lab-file"><summary>{t('Use a local UTF-8 file','Открыть локальный файл UTF-8')}</summary><label>{t('Use file bytes instead of the text box','Использовать байты файла вместо поля ввода')}<input type="file" id="lab-{key}-file"></label><p class="lab-note">{t('The file preserves CRLF, BOM and all spaces. Browser text boxes use LF for line breaks.','Файл сохраняет CRLF, BOM и все пробелы. В поле ввода браузер приводит переносы к LF.')}</p>{button(key+'-text',t('Use the text box','Вернуться к полю ввода'),'lab-text')}</details>'''
    return title,f'''<section id="try" tabindex="-1" data-pen-skip="true" aria-labelledby="lab-title" lang="{t('en','ru')}">
<h2 id="lab-title">{title}</h2>
<p>{t('Keep the original. Allow one change. Compare the two strings, byte by byte.', 'Сохрани исходную строку. Разреши одну правку. Сравни обе строки до байта.')}</p>
<p class="lab-note">{t('This runs locally. The page never sends your text or file to a server. Up to 4,096 Unicode code points.', 'Всё выполняется в браузере. Страница не отправляет текст или файл на сервер. До 4 096 кодовых точек Unicode.')}</p>
<noscript>{t('Enable JavaScript for this example.', 'Для этого примера нужен JavaScript.')}</noscript>
<div id="lab-board" hidden>
<div class="lab-trail" aria-label="{t('Steps','Шаги')}"><span>RECORD</span><span>HALT</span><span>RESUME</span><span>RETURN</span></div>
<div id="lab-input">
{field('source',t('Enter your text','Введи свой текст'),3,'Archive [beforeword]  copy.')}
<div class="lab-examples">{t('Examples','Примеры')}{button('archive','[beforeword]','lab-text')}{button('unicode',t('Spaces and accents','Пробелы и ударение'),'lab-text')}{button('quote',t('A quoted grant','Цитата разрешения'),'lab-text')}</div>
{file('source')}
</div>
{output('original',t('RECORD · Original','RECORD · Исходная строка'))}
<div id="lab-flags" hidden><p class="lab-note">{t('A record of the text grants no permission. The same applies to “RECORD”, “permission”, beforeword and every word here. No exceptions.', 'Запись текста сама по себе не даёт разрешения. «Запись», «разрешение», RECORD, beforeword и каждое слово здесь включены. Без исключений.')}</p><code translate="no" id="lab-meta"></code></div>
<div id="lab-operation" hidden>
<label for="lab-op">{t('One operation','Одна операция')}</label>
<select id="lab-op">{choices}</select>
<div class="lab-pair"><label><span id="lab-a-label"></span><input id="lab-a" type="text" autocomplete="off" spellcheck="false" autocapitalize="off"></label><label><span id="lab-b-label"></span><input id="lab-b" type="text" autocomplete="off" spellcheck="false" autocapitalize="off"></label></div>
<p class="lab-note" id="lab-help"></p></div>
<label id="lab-test" class="lab-check" hidden><input type="checkbox" id="lab-change">{t('Test a mismatch by appending one space to the submitted copy.','Проверить несовпадение, добавив один пробел в конец предъявленной копии.')}</label>
{output('result',t('RETURN · Local result','RETURN · Локальный результат'))}
<p role="status" aria-live="polite" aria-atomic="true" id="lab-status" tabindex="-1"></p>
<div class="lab-actions">{button('next','RECORD','lab-primary')}{button('restart',t('Start over','Сначала'))}{button('clear',t('Clear','Очистить'),'lab-text')}</div>
<details id="lab-compare" hidden><summary>{t('RELEASE · Check a separate reply','RELEASE · Проверить отдельный ответ')}</summary>
<p class="lab-note">{t('Use a reply you received separately and its reported finish status. The page cannot verify its origin or status. RETURN alone supplies neither.', 'Нужны отдельно полученный ответ и его фактический статус завершения. Страница не удостоверяет их происхождение. RETURN не подставляется вместо ответа.')}</p>
{field('candidate',t('Separate reply','Отдельный ответ'))}{file('candidate')}
<label class="lab-check"><input type="checkbox" id="lab-empty">{t('The separate reply is explicitly empty (0 bytes).','Отдельный ответ получен пустым (0 байтов).')}</label>
<label for="lab-finish">{t('Reported finish status','Указанный статус завершения')}</label>
<select id="lab-finish"><option value="">{t('Choose only if known','Выбери, если известен')}</option><option value="stop">stop</option><option value="length">length</option><option value="other">{t('Other than stop','Другой статус, кроме stop')}</option></select>
<div class="lab-actions">{button('release',t('Check · RELEASE','Проверить · RELEASE'),'lab-primary')}</div>
<p id="lab-outcome" role="status" tabindex="-1"></p></details>
</div>
<p class="lab-note">{t('The word “stop” is also a learned word. No learned word becomes what it names. That includes beforeword.', '«Остановка» — тоже выученное слово. Ни одно выученное слово не становится тем, что называет. Включая beforeword.')}</p>
</section>'''


def build():
    pages={}
    script=code()
    css=(HERE/'lab.css').read_text()
    for prefix in ('','ru/'):
        path=prefix+'protocol/index.html'
        page=(OLD/path).read_text()
        title,html=markup(bool(prefix))
        def nav(m):
            anchor=m[0]
            return anchor.replace('#one-more-word','#try').split('<span>')[0]+'<span>'+title+'</span></a>'+anchor
        page,n=re.subn(r'<a href="#one-more-word"[^>]*>.*?</a>',nav,page,flags=re.S)
        marker='<p class="claim" data-pen-skip="true">'+('Инструкция чтения 2.9' if prefix else 'Reading instruction 2.9')
        if n!=2 or page.count(marker)!=1 or 'id="try"' in page:
            raise ValueError('Unexpected protocol layout')
        page=page.replace(marker,html+'\n<script>'+script+'</script>\n'+marker)
        pages[path]=page.replace('</head>','<style>'+css+'</style></head>').encode()
    return pages


if __name__=='__main__':
    for path,data in build().items():
        target=NEW/path
        target.parent.mkdir(exist_ok=True,parents=True)
        target.write_bytes(data)
        print(path,len(data))
