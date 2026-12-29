"""Insert the current edition on three existing site sections, preserving published results and earlier links."""
import json,sys
from pathlib import Path as P
src,out=P(sys.argv[1]),P(sys.argv[2])
for lang in ['en','ru']:
    ru=lang=='ru'
    def t(en,rs):return rs if ru else en
    prefix=('ru/' if ru else '')+'protocol/'
    report='/'+prefix+'ai-labs/reading-211/'
    book='https://github.com/beforeword/protocol/blob/main/research/action-41/reading/'+lang+'.md'
    title=t('What did the model actually check?','Что именно проверила модель?')
    for section in ('','ai-labs/','leaderboard/'):
        key=prefix+section+'index.html'
        page=(src/key).read_text()
        assert report not in page
        if not section:
            marker='<section id="try"'
            title2=t('Read 2.11','Читать 2.11')
            q=t('Try to explain any word without using a single word you had to learn.','Попробуй объяснить любое слово без единого выученного слова.')
            text=t('Write an explanation below. Pick a word in it. Which one did you never have to learn? Now try writing an objection.',
                   'Напиши объяснение ниже. Выбери в нём слово. Какое из них тебе не пришлось выучить? А теперь попробуй написать возражение.')
            block=f'''<nav id="read211" data-pen-skip="true" aria-label="beforeword 2.11"><style>
#read211{{display:flex;flex-wrap:wrap;align-items:center;gap:.2rem 1.25rem;margin:.7em 0 1.15em;border-block:1px solid currentColor;padding:.3em 0}}
#read211 a{{display:flex;align-items:center;min-height:44px;max-width:100%;font-size:.96em;line-height:1.3;overflow-wrap:anywhere;text-underline-offset:.23em}}
</style><a href="{book}"><strong>{title2}</strong></a><a href="{report}">{title} →</a></nav>'''
            a=page.index('<h2 id="lw-title">');b=page.index('</h2>',a)+5
            old_title=page[a:b];new_title=f'<h2 id="lw-title">{q}</h2>\n<p>{text}</p>'
            page=page.replace(old_title,new_title)
        elif section=='ai-labs/':
            marker='<p class="case-note"><a href="/'+prefix+'ai-labs/decisions-5/'
            block=f'''<p class="case-note"><a href="{report}"><strong>2.11 · {title}</strong> {t("Compare the instruction alone with the rules, in English and Russian.","Сравни ответы с одной инструкцией и с правилами на русском и английском.")} →</a></p>'''
        else:
            marker='</header>'
            block=f'''<p><a href="{report}"><strong>2.11 · {t("English and Russian results","Результаты на английском и русском")} →</strong></a> · {t("The comparison below preserves the earlier 2.9 trial.","Ниже сохранено сравнение из испытания 2.9.")}</p>'''
        assert page.count(marker)==1,(key,marker,page.count(marker))
        new=page.replace(marker,block+'\n'+marker)
        assert new.replace(block+'\n','')==page
        dest=out/key;dest.parent.mkdir(exist_ok=True,parents=True);dest.write_text(new)
        print(key,len(new))
