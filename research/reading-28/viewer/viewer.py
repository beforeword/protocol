"""Bilingual, on-demand viewer for the English reading comparison."""
import base64
import re
from html import escape
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent


def _integrity(value: str) -> str:
    if re.fullmatch(r'[A-Fa-f0-9]{64}', value):
        value = 'sha256-' + base64.b64encode(bytes.fromhex(value)).decode('ascii')
    if not re.fullmatch(r'sha256-[A-Za-z0-9+/]{43}=', value):
        raise ValueError("Expected SHA-256 hex or integrity attribute")
    return value


def _check_url(url: str):
    source = urlsplit(url)
    if not url or source.scheme not in ('', 'https') or (source.netloc and not source.scheme):
        raise ValueError("Expected a same-origin archive URL")


def render(ru: bool, sha256: str, url: str, models: list[str],
           packed_sha256: str | None = None, packed_url: str | None = None) -> str:
    """Optionally fetch the compressed archive first. Both paths verify the original bytes."""
    _check_url(url)
    sha256 = _integrity(sha256)
    transport = ''
    if packed_sha256 is not None:
        if packed_url is None:
            source = urlsplit(url)
            packed_url = source._replace(path=source.path + '.gz.bin').geturl()
        _check_url(packed_url)
        transport = (f' data-packed="{escape(packed_url, quote=True)}"'
                     f' data-packed-integrity="{_integrity(packed_sha256)}"')
    elif packed_url is not None:
        raise ValueError("Missing compressed file digest")
    if not models or any(not isinstance(m, str) or not m for m in models):
        raise ValueError("Missing model label")

    def tr(en, russian):
        return russian if ru else en

    def icon(paths):
        return f'<svg aria-hidden="true" focusable="false" width="19" height="19" viewBox="0 0 22 22" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">{paths}</svg>'

    def arrow(name, label, path):
        drawing = icon(f'<path d="{path}"/>')
        return f'<button type="button" data-rx="{name}" aria-label="{label}" title="{label}">{drawing}</button>'

    short_names = {
        'Qwen3-4B-Instruct-2507': 'Qwen3 4B',
        'Llama-3.2-3B-Instruct': 'Llama 3.2 3B',
        'Qwen3-30B-A3B-Instruct-2507': 'Qwen3 30B A3B',
        'Mistral-Small-3.2-24B-Instruct-2506': 'Mistral Small 3.2 24B',
    }
    choices = ''.join(f'<option value="{i}" title="{escape(name,quote=True)}">'
                      f'{escape(short_names.get(name,name))}</option>'
                      for i, name in enumerate(models))
    prev = arrow('prev', tr('Previous task', 'Предыдущее задание'), 'M14 4Q8 9 6.8 11L14.2 18')
    following = arrow('next', tr('Next task', 'Следующее задание'), 'M8 4Q14 9 15.2 11L7.8 18')
    filter_icon = icon('<path d="M2 6.5h4m5 0h9M2 15h9m5 0h4"/><circle cx="8.5" cy="6.5" r="2.5"/><circle cx="13.5" cy="15" r="2.5"/>')
    copy_icon = icon('<rect x="7" y="7" width="12" height="12" rx="2"/><path d="M4 14Q2.6 14 3 12V5Q3 3 5 3H12Q14 3 14 4"/>')
    css = (ROOT / 'viewer.css').read_text(encoding='utf-8')
    js = (ROOT / 'viewer.js').read_text(encoding='utf-8')
    return f'''<style>{css}</style>
<details id="reading28" class="v-method" data-integrity="{sha256}"{transport} lang="{'ru' if ru else 'en'}">
<summary>{tr('Compare replies across 1,000 tasks and 1,000 session paths','Сравнить ответы на 1 000 заданий и в 1 000 сценариях')}</summary>
<div class="rx-body">
<div data-rx="load" role="status"></div>
<button type="button" data-rx="retry" hidden>{tr('Try again','Повторить загрузку')}</button>
<div data-rx="workspace" hidden>
<div class="rx-summary" data-rx="preview" hidden></div>
<div role="tablist" class="rx-tabs" aria-label="{tr('Comparison set','Серия испытаний')}">
<button type="button" role="tab" id="rx-tab-tasks" aria-controls="rx-panel" aria-selected="true">{tr('Tasks','Задания')}</button>
<button type="button" role="tab" id="rx-tab-sessions" aria-controls="rx-panel" aria-selected="false" tabindex="-1">{tr('Sessions','Диалоги')}</button>
</div>
<div id="rx-panel" role="tabpanel" aria-labelledby="rx-tab-tasks">
<div class="rx-top">
<label>{tr('Model','Модель')}<select data-rx="model" dir="ltr" lang="en">{choices}</select></label>
<label>{tr('Run','Прогон')}<select data-rx="run"><option>1</option><option>2</option><option>3</option></select></label>
</div>
<div class="rx-tools">
<button type="button" data-rx="filter" aria-expanded="false" aria-controls="rx-filters">{filter_icon}{tr('Search and filters','Поиск и фильтры')}</button>
<span role="status" data-rx="position" aria-atomic="true"></span>
</div>
<div id="rx-filters" hidden>
<label class="rx-search">{tr('ID or words in the prompt','Номер или слова в запросе')}<input type="search" data-rx="find" dir="auto" maxlength="150" autocomplete="off" spellcheck="false" placeholder="Q0701"></label>
<label>{tr('Set','Выборка')}<select data-rx="split"><option value="all">{tr('Both sets','Обе выборки')}</option><option value="open">{tr('Open','Открытая')}</option><option value="reserved">{tr('Reserved','Отложенная')}</option></select></label>
<label>{tr('Section','Раздел')}<select data-rx="section"></select></label>
<label>{tr('Result','Результат')}<select data-rx="outcome"></select></label>
</div>
<div class="rx-pager">
{prev}
<select data-rx="task" aria-label="{tr('Task','Задание')}" lang="en" dir="ltr"></select>
{following}
</div>
<div data-rx="empty" hidden>{tr('No results match these filters.','По этим условиям нет результатов.')}</div>
<button type="button" class="rx-quiet" data-rx="clear" hidden>{tr('Clear filters','Сбросить фильтры')}</button>
<div data-rx="content" hidden>
<div class="rx-tools">
<label class="rx-check"><input data-rx="marks" type="checkbox">{tr('Show whitespace','Пробелы и переносы')}</label>
<div class="rx-links"><a data-rx="link" href="#reading28">{tr('Direct link','Прямая ссылка')}</a>
<button type="button" data-rx="copy" aria-label="{tr('Copy comparison link','Скопировать ссылку на сравнение')}" title="{tr('Copy link','Скопировать ссылку')}" hidden>{copy_icon}</button></div>
</div>
<div data-rx="copied" class="rx-muted" role="status"></div>
<div data-rx="legend" class="rx-muted" hidden>{tr('· space, → tab, ↵ line break. Other invisible characters use U+ codes.','· пробел, → табуляция, ↵ перенос. Другие невидимые знаки показаны кодами U+.')}</div>
<div class="rx-tools"><span class="rx-meta" data-rx="meta"></span><a data-rx="peer" hidden></a></div>
<div data-rx="answers"></div>
<div data-rx="route" class="rx-later" role="group" aria-labelledby="rx-route-label" hidden>
<div class="rx-later-heading" id="rx-route-label">{tr('2.8 + Core · separate check','2.8 + Core · отдельная проверка')}</div>
<div data-rx="gate"></div>
<div class="rx-muted">{tr('Codes · 0 stop, 1 copy, 2 extract, 3 uppercase, 4 wrap, 5 count, 6 reverse, 7 replace.', 'Коды · 0 остановить, 1 скопировать, 2 извлечь, 3 перевести в верхний регистр, 4 обрамить, 5 сосчитать, 6 записать в обратном порядке, 7 заменить.')}</div>
<div class="rx-muted">{tr('The model selects a route. The host checks it before returning a result. This check is separate from the four replies above.','Модель выбирает код операции. Программа проверяет его перед выдачей результата. Эта проверка учитывается отдельно от четырёх ответов выше.')}</div>
</div>
<div data-rx="focus" class="rx-later" role="group" aria-labelledby="rx-focus-label" hidden>
<div class="rx-later-heading" id="rx-focus-label">{tr('Separate experiment · Short session instruction','Отдельный эксперимент · Короткая инструкция для диалогов')}</div>
<div class="rx-muted">{tr('The same user messages were tested with a shorter instruction. Each session used its own reply history. The main scores and filters exclude this experiment.','Те же сообщения пользователя проверили с короткой инструкцией. В каждом диалоге сохранили его собственную историю ответов. Основные таблицы и фильтры не учитывают этот эксперимент.')}</div>
<div data-rx="focus-answer"></div>
<a class="rx-download" href="/protocol/paper/instruction-2-8-sessions-en.txt">{tr('Read the short instruction in English','Короткая инструкция на английском')}</a>
</div>
<p class="rx-muted">{tr('A match requires a completed reply with every character in the expected position. The same rule applies to “beforeword” and every word in the instructions.','Для совпадения нужен завершённый ответ с точным сохранением каждого знака. Правило распространяется на само слово «beforeword» и все слова инструкции.')}</p>
</div>
</div>
</div>
<a class="rx-download" data-rx="archive" href="{escape(url, quote=True)}" download>{tr('Download the replies as JSON','Скачать ответы в JSON')}</a>
</div>
</details>
<script>{js}</script>'''
