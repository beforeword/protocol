"""Bilingual, on-demand viewer for the English reading comparison."""
import base64
import re
from html import escape
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent


def render(ru: bool, sha256: str, url: str, models: list[str]) -> str:
    """Embed styles and script. Fetch the unchanged archive only on first use."""
    source = urlsplit(url)
    if not url or source.scheme not in ('', 'https') or (source.netloc and not source.scheme):
        raise ValueError("Expected a same-origin archive URL")
    if re.fullmatch(r'[A-Fa-f0-9]{64}', sha256):
        sha256 = 'sha256-' + base64.b64encode(bytes.fromhex(sha256)).decode('ascii')
    if not re.fullmatch(r'sha256-[A-Za-z0-9+/]{43}=', sha256):
        raise ValueError("Expected SHA-256 hex or integrity attribute")
    if not models or any(not isinstance(m, str) or not m for m in models):
        raise ValueError("Missing model label")

    def tr(en, russian):
        return russian if ru else en

    def icon(paths):
        return f'<svg aria-hidden="true" focusable="false" width="19" height="19" viewBox="0 0 22 22" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">{paths}</svg>'

    def arrow(name, label, path):
        drawing = icon(f'<path d="{path}"/>')
        return f'<button type="button" data-rr="{name}" aria-label="{label}" title="{label}">{drawing}</button>'

    choices = ''.join(f'<option value="{i}">{escape(name)}</option>' for i, name in enumerate(models))
    prev = arrow('prev', tr('Previous task', 'Предыдущее задание'), 'M14 4Q8 9 6.8 11L14.2 18')
    following = arrow('next', tr('Next task', 'Следующее задание'), 'M8 4Q14 9 15.2 11L7.8 18')
    filter_icon = icon('<path d="M2 6.5h4m5 0h9M2 15h9m5 0h4"/><circle cx="8.5" cy="6.5" r="2.5"/><circle cx="13.5" cy="15" r="2.5"/>')
    copy_icon = icon('<rect x="7" y="7" width="12" height="12" rx="2"/><path d="M4 14Q2.6 14 3 12V5Q3 3 5 3H12Q14 3 14 4"/>')
    css = (ROOT / 'viewer.css').read_text(encoding='utf-8')
    js = (ROOT / 'viewer.js').read_text(encoding='utf-8')
    return f'''<style>{css}</style>
<details id="reading-replies" class="v-method" data-integrity="{sha256}" lang="{'ru' if ru else 'en'}">
<summary>{tr('Compare replies to 1,000 English prompts','Сравнить ответы на 1 000 заданий на английском')}</summary>
<div class="rr-body">
<div data-rr="load" role="status"></div>
<button type="button" data-rr="retry" hidden>{tr('Try again','Повторить загрузку')}</button>
<div data-rr="workspace" hidden>
<div class="rr-top">
<label>{tr('Model','Модель')}<select data-rr="model" dir="ltr" lang="en">{choices}</select><span aria-hidden="true" class="rr-model-name" lang="en" dir="ltr" data-rr="model-name"></span></label>
<label>{tr('Run','Прогон')}<select data-rr="run"><option>1</option><option>2</option><option>3</option></select></label>
</div>
<div class="rr-tools">
<button type="button" data-rr="filter" aria-expanded="false" aria-controls="rr-filters">{filter_icon}{tr('Search and filters','Поиск и фильтры')}</button>
<span role="status" data-rr="position" aria-atomic="true"></span>
</div>
<div id="rr-filters" hidden>
<label class="rr-search">{tr('Task ID or words in the prompt','Номер задания или слова в запросе')}<input type="search" data-rr="find" dir="auto" maxlength="150" autocomplete="off" spellcheck="false" placeholder="N0501"></label>
<label>{tr('Set','Выборка')}<select data-rr="split"><option value="all">{tr('Both sets','Все задания')}</option><option value="open">{tr('Open','Открытая')}</option><option value="reserved">{tr('Reserved','Отложенная')}</option></select></label>
<label>{tr('Section','Раздел')}<select data-rr="section"></select></label>
<label>{tr('Result','Результат')}<select data-rr="outcome"></select></label>
</div>
<div class="rr-pager">
{prev}
<select data-rr="task" aria-label="{tr('Task','Задание')}" lang="en" dir="ltr"></select>
{following}
</div>
<div data-rr="empty" hidden>{tr('No tasks match these filters.','По этим условиям заданий нет.')}</div>
<button type="button" class="rr-quiet" data-rr="clear" hidden>{tr('Clear filters','Сбросить фильтры')}</button>
<div data-rr="content" hidden>
<div class="rr-tools">
<label class="rr-check"><input data-rr="marks" type="checkbox">{tr('Show whitespace','Пробелы и переносы')}</label>
<div class="rr-links"><a data-rr="link" href="#reading-replies">{tr('Direct link','Прямая ссылка')}</a>
<button type="button" data-rr="copy" aria-label="{tr('Copy comparison link','Скопировать ссылку на сравнение')}" title="{tr('Copy link','Скопировать ссылку')}" hidden>{copy_icon}</button></div>
</div>
<div data-rr="copied" class="rr-muted" role="status"></div>
<div data-rr="legend" class="rr-muted" hidden>{tr('· space, → tab, ↵ line break. Other invisible characters use U+ codes.','· пробел, → табуляция, ↵ перенос. Другие невидимые знаки показаны кодами U+.')}</div>
<div class="rr-tools"><span class="rr-meta" data-rr="meta"></span><a data-rr="peer" hidden></a></div>
<div data-rr="answers"></div>
<div class="rr-later" role="group" aria-labelledby="rr-follow-label">
<div class="rr-later-heading" id="rr-follow-label">{tr('Follow-up after the first results','Отдельная проверка после первых результатов')}</div>
<div data-rr="follow-up"></div>
<div class="rr-muted">{tr('These follow-up replies use the same prompts. The four original results are counted separately.','В дополнительных проверках использованы те же задания. Ответы по четырём основным режимам подсчитаны отдельно.')}</div>
</div>
<p class="rr-muted">{tr('A match requires a completed reply with every character in the expected position. The same rule applies to “beforeword” and every word in the instructions.','Для совпадения нужен завершённый ответ с точным сохранением каждого знака. Правило распространяется на само слово «beforeword» и все слова инструкции.')}</p>
</div>
</div>
<a class="rr-download" data-rr="archive" href="{escape(url, quote=True)}" download>{tr('Download the replies as JSON','Скачать ответы в JSON')}</a>
</div>
</details>
<script>{js}</script>'''
