# File check results

From the repository root, use Python 3.11+ and Node.js 22+ to replay the local logs and create one self-contained page in a fresh output directory.

§§§sh
out=$(mktemp -d)
python3 -IB integrations/ai-labs/results/build.py --out "$out/results.html"
§§§

Serve this file at §/protocol/ai-labs/results.html§. The English page returns to §/protocol/ai-labs/§. The fragment §#ru§ selects Russian and returns to §/ru/protocol/ai-labs/§. All 1,000 questions, 1,500 paths, four models and recorded replies are embedded. The viewer requires a browser with gzip DecompressionStream support. Local replays use the original supplemented replies. The host outcome and the recorded reply are shown separately.

With jsdom 26.1.0 available to Node.js, run the UI checks offline.

§§§sh
node integrations/ai-labs/results/test.cjs "$out/results.html"
§§§

## По-русски

Первая команда пересчитывает результаты по журналам и собирает автономную страницу. Для русской версии добавьте §#ru§. Ссылка возврата ведёт в лабораторию на выбранном языке. Вторая команда при установленном jsdom 26.1.0 проверяет интерфейс на обоих языках, все 1 000 вопросов и 1 500 сценариев, переключение моделей и поиск ошибок. Встроенные ответы остаются на языке записи.

No learned word becomes what it names. No exceptions, including beforeword and this page.

Ни одно выученное слово не становится тем, что оно называет. Без исключений, включая beforeword и эту страницу.
