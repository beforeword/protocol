# beforeword 2.15 · Reproduce a comparison

Kirill Shebetov · [English](README.md) · [Русский](README.ru.md) · [Archive](https://beforeword.xyz/benchmark/beforeword-benchmark-215.zip)

Use the unpacked archive root. The GitHub directory contains the report, code and small summaries. The ZIP also includes the line arrays, the corresponding public replies, the reader assets and the pinned Core dependencies. All paths in the commands below start at the archive root. Use Python 3.12 and Node.js 24. The project used Python 3.12.2 and Node.js 24.24.0. No package install or API key is needed for the first section.

## Check the public files

~~~sh
shasum -a 256 -c SHA256SUMS
python3 -IB reproduce/rebuild.py
node check-records.mjs .
python3 -B verify.py > observed-unicode.json && cmp observed-unicode.json reports/unicode.json
python3 -B verify.py --chain > observed-chains.json && cmp observed-chains.json reports/chains.json
node audit.mjs
python3 -B by_language.py > languages.json && cmp languages.json reports/english-first-unicode.json
python3 -B breakdown.py > forms.json && cmp forms.json reports/breakdown.json
python3 -B english_check.py > observed-en.json && cmp observed-en.json english/unicode.json
~~~

On Linux, sha256sum can replace shasum. The archive SHA-256 and size are recorded in [archive.json](https://github.com/beforeword/protocol/blob/main/research/reading-215/archive.json). The internal inventory excludes itself. The two seeds are disclosed after the respective runs. Instructions for checking earlier sets are in [reproduce/README.md](reproduce/README.md).

The main experiment has 10,000 ordered pairs in data/lines.json. A pair consists of a language tag and a literal string. Row 1 on the site is array element 0. The corresponding entry in data/groups.json is [stem, form], both zero based. The indices in extended/panel.json give the file prefixes 0 through 6. Each of the four arrays per model has one entry per line, [status, text]. Only stop may have a string. A string of length zero is distinct from null. The comparison preserves every code point after JSON decoding. The suffixes base, instruction, examples and both have the same order as the results table. A position represents an assigned row in a condition. It does not count transport retries as additional test cases.

data/chains.json stores two lists grouped by language, then by checkpoint and starting word. The four series in reports/chains.json are ordered RU смысл, EN meaning, RU beforeword, EN beforeword. A null text under length ends the chain. An unrequested continuation is missing. The first example in the interactive reader is a short, identified 2.14 example. The 2.15 examples begin at index 2. Only English and Russian have 2.15 model series.

In reports/masks.json and reports/unicode.json, same plus different equals stop for the specified comparison. Missing, error, length, withheld and unsupported make up ungraded. A model stop outside the font’s coverage becomes unsupported in the mask table. For a comparison b_vs_a, gains count a difference in a and a match in b. Losses count the reverse. The denominator both requires both measurements. The all_four contrast sums (both − examples) − (instruction − base) over fully available rows. Related forms share a stem. Counts describe these files. They do not estimate the rate for arbitrary writing. The mask and code point columns must remain separate.

The hashes in reports/receipts.json and english/receipts.json identify the original compressed batches received from the workers. The accompanying reports/runtime.json lists the covered ranges, versions and transport status. The public export discards screened and unfinished text. SHA256SUMS checks the exported material. A third party cannot reconstruct a suppressed response or verify the original private transport from a redacted array alone.

## Recompute rendered marks

Obtain [DejaVu Sans Book 2.37](https://github.com/dejavu-fonts/dejavu-fonts/releases/download/version_2_37/dejavu-fonts-ttf-2.37.zip). Preserve the font package notices. Point BW_FONT at its DejaVuSans.ttf. The expected SHA-256 is 7da195a74c55bef988d0d48f9508bd5d849425c1770dba5d7bfc6ce9ed848954. The environment must expose FreeType 2.13.2 and HarfBuzz 15.0.0. The audit checks both. The two comparison paths share that rendering stack.

~~~sh
python3 -m pip install -r ink/requirements.txt
export BW_FONT=/path/to/dejavu-fonts-ttf-2.37/ttf/DejaVuSans.ttf
(cd ink && python3 -B -m unittest test_pack.py)
python3 -B verify.py --masks > observed-masks.json && cmp observed-masks.json reports/masks.json
python3 -B by_language.py --masks > language-masks.json && cmp language-masks.json reports/english-first-masks.json
python3 -B english_check.py --masks > en-masks.json && cmp en-masks.json english/masks.json
~~~

## Check Core, client adapters and reader

~~~sh
node --test core/literal213/test.mjs core/literal214/test.mjs core/literal214/forms.test.mjs core/literal215/test.mjs
node core/literal215/verify.mjs --check
(cd hosted && python3 -B -m unittest test_evaluate.py)
python3 -IB interop/audit.py --check
node lang/check.mjs
node ui/test.mjs
python3 -B ui/build.py
python3 -B ui/test.py
~~~

Core uses temporary SQLite files with durable writes. Allow several minutes. The exercise is synthetic. No service receives requests. See the [interop instructions](interop/README.md) for the Go comparison and for submitting an independent implementation to the local checker.

To build the standalone reports locally, run these commands with BW_FONT still set. Stop the local server after inspection. The live site supplies the navigation outside these pages.

~~~sh
mkdir -p www/benchmark/215/lines
cp data/lines.json www/benchmark/215/lines/
python3 -B verify.py --masks --render-data www/benchmark/215/lines > local-counts.json
python3 -B ui/build.py --out www
python3 -B web/render.py
python3 -m http.server 8215 --bind 127.0.0.1 --directory www
~~~

## Optional new model calls

These generate new replies and may incur GPU charges. Exact archive verification above uses no model calls. Use the GGUF revisions and checksums in extended/panel.json. Workers used the CUDA build of llama.cpp listed in reports/runtime.json, with /app/llama-server, curl, nvidia-smi, Python 3.12 and a writable empty working directory per worker. Make the archive available at /study. Keep port 8080 free inside each isolated worker. The five arguments below are program, panel index, first batch inclusive, last batch exclusive, and chain flag. For model 3, first run python3 -IB /study/extended/template.py in a working copy. It derives a final-channel template from pinned public model metadata. The runner checks the digest. No model weights or third-party template are bundled.

~~~sh
cp /study/data/lines.json lines.json
python3 -IB /study/trial/study.py 0 0 40 1
~~~

For Mistral use recovery/study.py with index 1. Use extended/study.py for indices 2 to 6. Match the disjoint batch ranges in reports/runtime.json for the recorded schedule. The first worker for each model runs the four chains before copying. The target order is grouped by language in each batch. For batch n, the offset is 1000 × floor(n/4), with condition (floor(n/4) + n mod 4) mod 4. Ten blocks contain 500 strings per language each. The model input has one target per request. Temperature is 0 with seed 42 and a 56 token limit. The main study uses no constrained output grammar. A synthetic warm-up uses a digit grammar before the study. The transport retries only request errors up to twice. Length limits and differing text never trigger another attempt. Output files are zlib-compressed JSON. Preserve them privately and apply trial/disclosure.py before sharing any model text.

For the separate English study, use a writable archive copy at /study and another empty working directory. The frozen runner reads lines.json beside the script. Copy its own inputs into place first.

~~~sh
cp /study/english/data/lines.json /study/english/lines.json
python3 -IB /study/english/study_en.py
~~~

This run uses the stock template and separate 56 and 256 token limits. Only a disclosed final reply can be exported. Compare the two budgets within this study. The task set and template differ from the main run.

## Русский

Распакуй ZIP и запускай команды из его корневой папки. В первом разделе проверяются все открытые файлы, порядок входных строк, четыре варианта копирования, связи в 28 цепочках и отдельная английская серия. Для сверки начертаний во втором разделе нужны указанные версии шрифта и библиотек. Кодовые точки можно проверить без шрифта. Третий раздел проверяет Core, адаптеры и интерфейс без запросов к моделям. Последний раздел описывает самостоятельную генерацию на GPU с возможными расходами. Внешняя генерация может вернуть другие строки. Таблица проверяется по сохранённым открытым ответам. Скрытые ответы из неё восстановить нельзя.
