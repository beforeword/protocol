"""Markup for the self-contained, lazy Wave 68 reply viewer."""
from html import escape


def markup(ru: bool, integrity: str) -> str:
    def tr(en, russian):
        return russian if ru else en

    def arrow(direction):
        label = tr('Previous task', 'Предыдущее задание') if direction == 'prev' else tr('Next task', 'Следующее задание')
        path = 'M15 5l-7 7 7 7' if direction == 'prev' else 'M9 5l7 7-7 7'
        return f'<button type="button" data-wr="{direction}" aria-label="{label}" title="{label}"><svg aria-hidden="true" focusable="false" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="{path}"/></svg></button>'

    return f'''<details id="wave68-replies" class="v-method" data-integrity="{escape(integrity,quote=True)}" lang="{'ru' if ru else 'en'}">
<summary>{tr("Compare replies to 1,000 English prompts","Сравнить ответы на 1 000 заданий на английском")}</summary>
<div class="wr-body">
<noscript><a href="/protocol/paper/wave68-replies.json">{tr("Download the replies as JSON","Скачать ответы в JSON")}</a></noscript>
<div data-wr="load" role="status" aria-live="polite"></div>
<button type="button" data-wr="retry" hidden>{tr("Try again","Повторить загрузку")}</button>
<div data-wr="workspace" hidden>
<div class="wr-top">
<label>{tr("Model","Модель")}<select data-wr="model" dir="ltr" lang="en"></select></label>
<label>{tr("Repeat","Повтор")}<select data-wr="repeat"><option>1</option><option>2</option><option>3</option></select></label>
</div>
<div class="wr-tools">
<button type="button" data-wr="filter" aria-expanded="false" aria-controls="wr-filters"><svg aria-hidden="true" focusable="false" width="17" height="17" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"><path d="M2 6h4m4 0h8M2 14h8m4 0h4"/><circle cx="8" cy="6" r="2"/><circle cx="12" cy="14" r="2"/></svg><span data-wr="filter-title">{tr("Find or filter","Поиск и фильтры")}</span></button>
<span role="status" data-wr="position" aria-live="polite" aria-atomic="true"></span>
</div>
<div id="wr-filters" hidden>
<label class="wr-search">{tr("Task ID or prompt text","Номер задания или текст запроса")}<input data-wr="find" type="search" dir="auto" maxlength="120" autocomplete="off" spellcheck="false" placeholder="W0111 · beforeword"></label>
<label>{tr("Section","Раздел")}<select data-wr="section"></select></label>
<label>{tr("Results","Результат")}<select data-wr="outcome"></select></label>
</div>
<div class="wr-pager">
{arrow('prev')}
<select data-wr="task" aria-label="{tr("Task","Задание")}" dir="ltr"></select>
{arrow('next')}
</div>
<div data-wr="empty" hidden>{tr("No tasks match these filters.","По этим условиям заданий нет.")}</div>
<button type="button" class="wr-quiet" data-wr="clear" hidden>{tr("Clear filters","Сбросить фильтры")}</button>
<div data-wr="content" hidden>
<div class="wr-tools">
<label class="wr-check"><input data-wr="marks" type="checkbox">{tr("Show whitespace","Пробелы и переносы")}</label>
<div class="wr-links"><a data-wr="link" href="#wave68-replies">{tr("Direct link","Прямая ссылка")}</a>
<button type="button" data-wr="copy" aria-label="{tr("Copy comparison link","Скопировать ссылку на сравнение")}" title="{tr("Copy link","Скопировать ссылку")}" hidden><svg aria-hidden="true" focusable="false" width="18" height="18" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.55" stroke-linecap="round" stroke-linejoin="round"><rect x="6.5" y="6.5" width="10.5" height="11" rx="2"/><path d="M4 13H3.5A1.5 1.5 0 0 1 2 11.5V4a2 2 0 0 1 2-2h7.5A1.5 1.5 0 0 1 13 3.5V4"/></svg></button></div>
</div>
<div data-wr="copied" class="wr-muted" role="status" aria-live="polite"></div>
<div data-wr="legend" class="wr-muted" hidden>{tr("· space, → tab, ↵ line break. Other spacing uses U+ codes.","· пробел, → табуляция, ↵ перенос. Прочие пробельные знаки показаны кодами U+.")}</div>
<div class="wr-meta" data-wr="meta"></div>
<div data-wr="answers"></div>
<div data-wr="note" class="wr-muted"></div>
</div>
</div>
</div>
</details>'''
