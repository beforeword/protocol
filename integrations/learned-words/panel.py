"""Self-contained reading exercise for the public protocol page."""
from html import escape
from pathlib import Path

HERE=Path(__file__).resolve().parent


def render(ru: bool) -> str:
    def t(en, russian):
        return russian if ru else en

    samples = (
        t("Science explains the world.", "Наука объясняет мир."),
        t("I agree", "я согласен"),
        t("sound", "звук"),
        t("bytes", "байты"),
        t("accuracy", "точность"),
        t("understanding", "понимание"),
        t("convention", "условность"),
        t("agreement", "согласие"),
        "beforeword",
    )
    choices="".join(f'<button type="button" data-lw-sample="{escape(s)}">{escape(s)}</button>' for s in samples)
    style=(HERE/"panel.css").read_text(encoding="utf-8")
    script=(HERE/"panel.js").read_text(encoding="utf-8")
    return f'''<section id="learned-words" data-pen-skip="true" aria-labelledby="lw-title" lang="{t("en","ru")}" tabindex="-1">
<h2 id="lw-title">{t("Try to object without using a single word you learned.", "Попробуй возразить без единого выученного слова.")}</h2>
<!--BW-INTRO-->
<style>{style}</style>
<noscript>{t("This exercise uses JavaScript.", "Для этого опыта нужен JavaScript.")}</noscript>
<div id="lw-board" hidden>
<div class="lw-line"><label for="lw-text">{t("Your objection", "Твоё возражение")}</label><button type="button" id="lw-clear" disabled>{t("Clear","Очистить")}</button></div>
<textarea id="lw-text" dir="auto" rows="2" spellcheck="false" autocorrect="off" autocapitalize="off" autocomplete="off" aria-describedby="lw-private" placeholder="{t("Write here or choose an example below","Напиши здесь или выбери пример ниже")}"></textarea>
<div id="lw-private">{t("Your text stays in this browser.", "Текст остаётся в этом браузере.")}</div>
<div class="lw-samples" role="group" aria-label="{t("Examples","Примеры")}">{choices}</div>
<div id="lw-view" hidden>
<div class="lw-note" id="lw-written">{t("As written", "Как записано")}</div>
<div id="lw-copy" dir="auto" role="region" tabindex="0" aria-labelledby="lw-written"></div>
<div class="lw-note" id="lw-apart">{t("One sign at a time", "По одному знаку")}</div>
<div id="lw-glyphs" dir="auto" aria-hidden="true"></div>
<div id="lw-limit" hidden>{t("Only the first 96 signs are separated here. The full text is above.", "Здесь разделены только первые 96 знаков. Выше — весь текст.")}</div>
<div id="lw-unavailable" hidden>{t("This browser cannot separate the signs. The full text is above.", "Этот браузер не поддерживает разделение знаков. Выше — весь текст.")}</div>
<div class="lw-ask">{t("Which of these signs is what the word names?", "Какой из этих знаков и есть то, что называет слово?")}</div>
<button type="button" id="lw-repeat" aria-controls="lw-again" aria-expanded="false" disabled>{t("Repeat three times","Повторить три раза")}<svg viewBox="0 0 36 18" width="36" height="18" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path stroke-width="1.5" d="M2 5Q9 13 32 9M24 3Q29 7 33 9L25 16"/><path d="M3 6Q17 14 31 9"/></svg></button>
<div id="lw-again" hidden>
<div id="lw-echo" role="region" tabindex="0" aria-label="{t("Three repetitions","Три повтора")}"></div>
<div id="lw-question" class="lw-ask" tabindex="-1">{t("Does repeating the words amount to understanding them?", "Стало ли повторение слов их пониманием?")}</div>
<div class="lw-frame">{t("“Repetition” and “understanding” are learned words too. So is every word in the question above.", "«Повторение» и «понимание» — тоже выученные слова. Как и все слова в самом вопросе.")}</div>
</div>
</div>
</div>
<!--BW-END-->
<script>{script}</script>
</section>'''
