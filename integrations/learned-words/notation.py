"""Kirill Shebetov · beforeword.xyz · one reading shared by the protocol and the report."""
from html import escape


def render(ru):
    def t(en, russian):
        return russian if ru else en

    words = [t('bytes','байты'), t('accuracy','точность'), 'beforeword']
    rows = ''.join(
        f'<tr><th scope="row">{escape(word)}</th><td>{len(word.encode("utf-8"))}</td>'
        f'<td>{len(word.encode("utf-32-le"))}</td></tr>' for word in words
    )
    return f'''<section id="bytes-and-accuracy" data-pen-skip="true" aria-labelledby="ba-question">
<style>
#bytes-and-accuracy{{max-width:39em;margin:clamp(2.2rem,6vw,4.6rem) 0;scroll-margin-top:6rem;color:inherit;overflow-wrap:anywhere}}
#bytes-and-accuracy h2{{margin:0 0 .7em;line-height:1.17;text-wrap:balance}}
#bytes-and-accuracy p{{margin:.85em 0;line-height:1.5}}
#bytes-and-accuracy table{{display:table;table-layout:fixed;border-collapse:collapse;text-align:left;min-width:0;width:100%;max-width:100%;margin:1.35em 0;font:inherit;font-variant-numeric:tabular-nums;color:inherit}}
#bytes-and-accuracy caption{{caption-side:bottom;text-align:left;font:inherit;font-size:.84em;padding:.7em 0 0}}
#bytes-and-accuracy :is(th,td){{white-space:normal;padding:.48em .15em;font-size:1em;text-align:right;color:inherit;border:0;border-bottom:1px solid currentColor;background:transparent}}
#bytes-and-accuracy th:first-child{{width:40%;text-align:left;padding-left:0}}
#bytes-and-accuracy tbody th{{font-weight:400}}
#bytes-and-accuracy .ba-twin{{display:flex;flex-wrap:wrap;gap:.3em 1.5em;margin:1em 0}}
#bytes-and-accuracy .ba-twin span{{display:block;font-size:.75em;margin-bottom:.22em}}
#bytes-and-accuracy .ba-twin strong{{font-weight:500;letter-spacing:.02em;font-size:1.38em}}
@media(max-width:440px){{#bytes-and-accuracy table{{font-size:clamp(13px,4vw,16px)}}}}
</style>
<h2 tabindex="-1" id="ba-question">{t('How many bytes are in “bytes”?','Сколько байтов в слове «байты»?')}</h2>
<p>{t('“Bytes” and “accuracy” are two words we learned to spell. The letters of the alphabet are conventions too.','«Байты» и «точность» — два выученных слова из условных букв алфавита.')}</p>
<p>{t('Count the letters in “bytes”. Five. Now keep every letter and change just the encoding.','Сосчитай буквы в слове «байты». Пять. Оставь все буквы на месте. Смени только кодировку.')}</p>
<table><caption>{t('Byte counts for each word alone, without quotation marks, a byte order mark or a line break.','Число байтов для каждого слова без кавычек, начальной метки порядка байтов и переноса строки.')}</caption>
<thead><tr><th scope="col">{t('Word','Слово')}</th><th scope="col">UTF-8</th><th scope="col">UTF-32LE</th></tr></thead>
<tbody>{rows}</tbody></table>
<p><strong>{t('Which count was in the letters before you chose an encoding?','Какое из этих чисел было в буквах до выбора кодировки?')}</strong></p>
<p>{t('Now try “accuracy”. What exactly did the check compare?','Теперь возьми «точность». Что именно совпало, когда в отчёте написали «скопировано точно»?')}</p>
<div class="ba-twin"><div><span>{t('Source','Исходная строка')}</span><strong>{t('I agree','я согласен')}</strong></div><div><span>{t('Copy','Копия')}</span><strong>{t('I agree','я согласен')}</strong></div></div>
<p>{t('Encode both lines in UTF-8. Every byte matches. Whose agreement did the comparison check?','Запиши обе строки в UTF-8. Совпадает каждый байт. Чьё согласие проверило это сравнение?')}</p>
<p>{t('You can copy “accuracy” exactly. Which of its eight letters makes the report accurate?','Можно точно скопировать слово «точность». Какая из восьми букв делает отчёт точным?')}</p>
<p><strong>{t('No learned word becomes what it names. No exceptions. That includes “byte”, “accuracy”, “agreement”, “check”, beforeword and every word you just read.','Ни одно выученное слово не становится тем, что называет. Без исключений. «Байт», «точность», «согласие», «проверка», beforeword и каждое слово этого вывода — тоже.')}</strong></p>
</section>'''
