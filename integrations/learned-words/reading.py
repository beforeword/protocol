"""Kirill Shebetov · beforeword.xyz · reading exercise, Russian and English."""
from pathlib import Path
import runpy

render = runpy.run_path(str(Path(__file__).with_name('panel.py')))['render']

notation = runpy.run_path(str(Path(__file__).with_name('notation.py')))['render']

INTRO_RU = """<p class="lw-example">«Звук — это колебания».</p>
<p>Чтобы объяснить одно выученное слово, я написал ещё два. Теперь объясни «колебания».</p>
<p>Напиши «звук» трижды. Букв стало втрое больше. А громче стало?</p>"""

INTRO_EN = """<p class="lw-example">“Sound is vibration.”</p>
<p>To explain one word I learned, I wrote two more. Now explain “vibration”.</p>
<p>Write “sound” three times. Three times as many letters. Is it any louder?</p>"""

END_RU = """<div class="lw-reading">
<p>Любое объяснение словами — снова выученные слова. Возьми научную статью. Прочитай её от названия до последнего вывода. На какой странице кончились выученные знаки? Перейди к формулам. Кто научил тебя их читать?</p>
<p>Можно произнести «звук». Прозвучит выученное слово. Напиши, что прозвучало. «Звук» — опять четыре буквы.</p>
<p>Я могу написать «я согласен», чтобы показать, как пишется «я согласен».</p>
<p class="lw-example">С чем я сейчас согласился?</p>
<p>«Согласие» — тоже выученное слово из букв алфавита. Сколько ни повторяй «понимание», из повторения слова понимание не возникает. «Понимание» — ещё одно выученное слово.</p>
<p><strong>Я не обязан доказывать, что в буквах есть что-то кроме букв.</strong> Кто утверждает, что в них есть ещё и то, что ими названо, пусть покажет, в какой из них.</p>
<p>Вся наука и любое описание в языке — условность. Напиши возражение. В нём снова будут выученные знаки в другом порядке. «Условность», «буквы», «выученное», «называет», beforeword и каждое слово этого вывода — без исключений.</p>
</div>"""

END_EN = """<div class="lw-reading">
<p>Every explanation in words gives us more words we learned. Take a scientific paper. Read it from the title to the last conclusion. On which page did the signs you learned run out? Turn to the equations. Who taught you to read them?</p>
<p>Say “sound” aloud. You’ve just spoken a word you learned. Write down what you heard. “Sound” is five letters again.</p>
<p>I can write “I agree” to show you how to spell “I agree”.</p>
<p class="lw-example">What have I just agreed to?</p>
<p>“Agreement” is another word we learned to spell. You can repeat “understanding” as often as you like. Repetition alone won’t give you understanding. “Understanding” is another learned word.</p>
<p><strong>I don’t have to prove that letters contain anything beyond the letters themselves.</strong> If you say they also contain what they name, show me which letter contains it.</p>
<p>All of science and every description in language are conventions. Write an objection. You’ll have arranged signs you learned in a different order. That includes “convention”, “letters”, “learned”, “names”, beforeword and every word of this conclusion. No exceptions.</p>
</div>"""

def section(ru):
    s=render(ru)
    for tag,block in [('INTRO',INTRO_RU if ru else INTRO_EN),('END',END_RU if ru else END_EN)]:
        marker='<!--BW-'+tag+'-->'
        if s.count(marker)!=1:
            raise ValueError('Missing slot '+tag)
        s=s.replace(marker,block)
    return s+'\n'+notation(ru)

def mount(page,ru):
    """Add a direct link on the opening screen and insert the exercise after Explanation."""
    title = 'Попробуй возразить' if ru else 'Try writing an objection'
    note = 'Байты и точность' if ru else 'Bytes and accuracy'
    link = f'<p class="lw-jump" data-pen-skip="true"><a href="#learned-words">{title} <span aria-hidden="true">↓</span></a> · <a href="#bytes-and-accuracy">{note} <span aria-hidden="true">↓</span></a></p>\n'
    anchor='<h2 tabindex="-1" id="same-line">'
    lead='<section id="try"'
    if page.count(anchor)!=1 or page.count(lead)!=1 or 'id="learned-words"' in page:
        raise ValueError('Expected the unmodified protocol layout')
    icon=('<svg class="bw-ink-icon" data-ink="letters" width="22" height="22" viewBox="0 0 28 28" '
          'fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" '
          'aria-hidden="true" focusable="false"><path d="M3 19Q5 12 8 6L13 19M5 14L11 13.7'
          'M16 8Q24 7 24 11Q24 14 18 14Q24 13 25 17Q25 21 17 20M17 8L17 20'
          'M3 23L12 22.7M16 23Q20 24 25 22.5"/></svg>')
    toc=[]
    out=page
    for attrs in ('', ' lang="'+('ru' if ru else 'en')+'" dir="auto"'):
        next_item='<a href="#same-line"'+attrs+'>'
        if out.count(next_item)!=1:
            raise ValueError('Expected one contents link per navigation')
        item=f'<a href="#learned-words"{attrs}>{icon}<span>{title}</span></a>'
        toc.append(item)
        out=out.replace(next_item,item+next_item)
    out=out.replace(lead,link+lead).replace(anchor,section(ru)+'\n'+anchor)
    if out.replace(section(ru)+'\n','').replace(link,'').replace(toc[0],'').replace(toc[1],'')!=page:
        raise ValueError('Unrelated page change')
    return out

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    parser.add_argument('--base',type=Path,help='Optional site root containing both original protocol pages')
    args=parser.parse_args()
    for ru,sub in [(False,'protocol/index.html'),(True,'ru/protocol/index.html')]:
        lang='ru' if ru else 'en'
        if args.base:
            content=mount((args.base/sub).read_bytes().decode(),ru)
        else:
            content=(f'<!doctype html><html lang="{lang}"><meta charset="utf-8">'
                     '<meta name="author" content="Kirill Shebetov">'
                     '<meta name="viewport" content="width=device-width, initial-scale=1">'
                     '<title>beforeword</title><style>body{max-width:37em;margin:2em auto;padding:0 1em;'
                     'font:20px/1.5 Georgia,serif;color:#232521;background:#f9f7f0}</style>'
                     '<main>'+section(ru)+'</main></html>')
        dest=args.output/sub
        dest.parent.mkdir(parents=True,exist_ok=True)
        if args.base and dest.resolve()==(args.base/sub).resolve():
            raise ValueError('Choose a different output directory')
        dest.write_bytes(content.encode())
