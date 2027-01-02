"""Independent offline audit of 2.17 and 2.17.1 positioned marks.

From the study directory, set BW_FONT to the pinned DejaVuSans.ttf and use
the local packages in ink/requirements.txt. In the working tree run
    . ./env_check.sh
    python3 -B check_marks.py --partial
    python3 -B check_marks.py

No scorer, dataset generator, model or transport is imported. This checks
published replies, scores and totals. It cannot attest to reply provenance.
"""
import argparse
from collections import Counter
from functools import cache
from hashlib import sha256
import json
import os
from pathlib import Path
from struct import Struct
import sys
import time
import unicodedata as ud

ROOT = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
if (ROOT / "ink/.deps").is_dir():
    sys.path.append(str(ROOT / "ink/.deps"))
import freetype as ft
import uharfbuzz as hb

FONT = "7da195a74c55bef988d0d48f9508bd5d849425c1770dba5d7bfc6ce9ed848954"
# Version, block prefix, frozen lock, published source rows, replay rows.
SERIES = (
    ("2.17", "p",
     "43a2924ae4410dcccd5b90216f000b6545aa5688039f9f0544180c32a955cdb3",
     "645e70bae7c16cf5e14a81fb504ed7e10d4d0157fe3b831a51f071630e0aa724",
     "5f0beb6a0773145d0cdffc3779653bde6327080ae1779497233b840f8709fbc7"),
    ("2.17.1", "f",
     "0452f2aad06ee7a4cf7831901f6e6957f0ca21f64a0eebfb0b691f5e9e35007e",
     "2b2e6c503719613c22cf2977ef31b3cd2a779e07a9aa67c07b1e2efa4ab30e48",
     "97e1fb59a72fb21b0a5e8dc6004856d3e9e97e987f3316efccd009d5c92fa899"),
)
PANEL = {0, 1, 2, 4, 5}


def check(ok, where):
    if not ok:
        raise ValueError(where)


def equal(actual, expected, where):
    # In JSON a true value, a floating-point 1.0 and an integer 1 are distinct.
    check(type(actual) is type(expected) and actual == expected, where)


def read(path, digest=None):
    raw = path.read_bytes()
    if digest is not None:
        equal(sha256(raw).hexdigest(), digest, f"{path} SHA-256 mismatch")
    return json.loads(raw.decode("utf-8"))


class Raster:
    """Assign each distinct (width, height, pixel bytes) an exact local ID.

    IDs are shared across both series. This is interning by full equality,
    not a glyph-index comparison. Coordinates include bearings. Fixed-size
    records and a final two-coordinate trailer make boundaries unambiguous.
    """
    mark = Struct(">iiI")
    pen = Struct(">ii")
    flags = ft.FT_LOAD_NO_BITMAP | ft.FT_LOAD_NO_HINTING

    def __init__(self, path):
        equal(ft.version(), (2, 13, 2), "expected FreeType 2.13.2")
        equal(hb.version_string(), "15.0.0", "expected HarfBuzz 15.0.0")
        data = path.read_bytes()
        equal(sha256(data).hexdigest(), FONT, "unexpected font bytes")
        self.face = ft.Face.from_bytes(data)
        self.face.set_pixel_sizes(64, 64)
        self.font = hb.Font(hb.Face(data))
        self.font.scale = (4096, 4096)
        self.font.ppem = (64, 64)
        self.cmap = {chr(cp): index for cp, index in self.face.get_chars() if index}
        self.blanks = {index for char, index in self.cmap.items() if ud.category(char) == "Zs"}
        self.images = {}

    @cache
    def covered(self, char):
        if char not in self.cmap or ud.category(char).startswith("C"):
            return False
        if ud.category(char) in ("Zl", "Zp") or ud.bidirectional(char) in ("AL", "AN", "R"):
            return False
        if char in ("\u034f", "\ufffd") or "\ufe00" <= char <= "\ufe0f":
            return False
        self.face.load_char(ord(char), self.flags)
        return ud.category(char) == "Zs" or bool(self.face.glyph.outline.n_points)

    @cache
    def rasterize(self, index):
        self.face.load_glyph(index, self.flags)
        slot = self.face.glyph
        slot.render(ft.FT_RENDER_MODE_NORMAL)
        tile = slot.bitmap
        w, h, stride = tile.width, tile.rows, tile.pitch
        if not w or not h:
            return None
        check(tile.pixel_mode == ft.FT_PIXEL_MODE_GRAY and stride >= w,
              "expected non-inverted greyscale rows")
        raw = bytes(tile.buffer)
        pixels = b"".join(raw[n * stride:n * stride + w] for n in range(h))
        check(len(pixels) == w * h, "truncated glyph bitmap")
        if not any(pixels):
            return None
        image = self.images.setdefault((w, h, pixels), len(self.images))
        return slot.bitmap_left, slot.bitmap_top, image

    @cache
    def fingerprint(self, text):
        if not text or text.isspace() or not all(self.covered(c) for c in text):
            return None
        shaped = hb.Buffer()
        shaped.add_utf8(text.encode("utf-8"))
        shaped.direction = "ltr"
        shaped.language = "und"
        shaped.script = "Latn"
        hb.shape(self.font, shaped)
        # Bias by half a pixel once. Arithmetic shifts round ties upward,
        # including negative offsets. Keep fractional advances until placement.
        x, y = 32, 32
        result = bytearray()
        moves = shaped.glyph_positions
        for j, glyph in enumerate(shaped.glyph_infos):
            shift = moves[j]
            index = glyph.codepoint
            if not index:
                return None
            tile = self.rasterize(index)
            if tile is not None:
                left, top, image = tile
                result.extend(self.mark.pack(left + ((x + shift.x_offset) >> 6),
                                             top + ((y + shift.y_offset) >> 6), image))
            elif index not in self.blanks:
                return None
            x += shift.x_advance
            y += shift.y_advance
        return bytes(result) + self.pen.pack(x >> 6, y >> 6) if result else None

    def compare(self, a, b):
        # Even a code-point match requires a real positioned raster here.
        left, right = self.fingerprint(a), self.fingerprint(b)
        if left is None or right is None:
            return None
        return int(left == right)

    def controls(self):
        for expected, pairs in (
            (1, [("Ы", "Ы"), ("A", "А"), ("é", "e\u0301"), ("ff", "ﬀ"), ("a b", "a\u00a0b")]),
            (0, [("a b", "a\u2009b"), ("a ", "a"), ("а b", "аb "), ("к", "k"), ("И", "Й")]),
            (None, [(x, x) for x in ("", " ", "a\nb", "a\u200d", "אב", "𐀀", "\ufffd")]),
        ):
            for a, b in pairs:
                equal(self.compare(a, b), expected, "raster control failed")


def inspect_rows(raster, rows, ids, sources, block, absent):
    equal(len(rows), 10000, block + " array length")
    allowed = set(ids)
    check(all(i in allowed or row is None for i, row in enumerate(rows)),
          block + " row outside assignment")
    grades = {}
    for start in range(0, len(ids), 1000):
        chunk = ids[start:start+1000]
        name = f"{block}_{start // 1000}"
        present = [i for i in chunk if rows[i] is not None]
        if not present:
            absent.add(name)
            continue
        equal(len(present), len(chunk), name + " incomplete block")
        for i in present:
            where = f"{name} id={i}"
            row = rows[i]
            text = row["text"]
            check((row["state"] == "stop" and type(text) is str) or
                  (row["state"] != "stop" and text is None), where + " invalid final text")
            source = sources[i][1]
            value = raster.compare(source, text) if text else None
            equal(row["marks"], value, where + " marks mismatch")
            equal(row["unicode"], int(source == text) if text else None, where + " Unicode mismatch")
            grades[i] = value
    return grades


def totals(report, ids, grades, where):
    scores = Counter(grades[i] for i in ids if i in grades)
    for name, n in (("planned", len(ids)), ("received", sum(scores.values()))):
        equal(report[name], n, where + " " + name)
    for name, n in (("same", scores[1]), ("different", scores[0]), ("n", scores[0] + scores[1])):
        equal(report["marks"][name], n, where + " marks." + name)


def summaries(model, assignments, sources, marks, where):
    for lang in ("all", "en", "ru"):
        info = model[lang]
        label = where + " " + lang
        ids = [[i for i in assignment if lang == "all" or dataset[i][0] == lang]
               for assignment, dataset in zip(assignments, sources, strict=True)]
        for k, block in enumerate(ids):
            totals(info["arms"][k], block, marks[k], f"{label} arm {k}")
        groups = {item[2] for item in sources[2]}
        equal(set(info["groups"]), groups, label + " groups")
        for family in groups:
            subset = [i for i in ids[2] if sources[2][i][2] == family]
            totals(info["groups"][family], subset, marks[2], label + " " + family)
        for k in (0, 1):
            pairs = [(marks[2].get(i), marks[k].get(i)) for i in ids[k]]
            paired = [(a, b) for a, b in pairs if a is not None and b is not None]
            counts = Counter(paired)
            expected = dict(n=len(paired), on=sum(a for a, _ in paired), off=sum(b for _, b in paired),
                            gain=counts[1, 0], loss=counts[0, 1], both=counts[1, 1], neither=counts[0, 0])
            actual = info["pairs"][f"{k}2"]["marks"]
            for key, value in expected.items():
                equal(actual[key], value, f"{label} pair {k}2 marks.{key}")


def inspect(folder, spec, raster, partial):
    version, mode, lock, inputs, replay = spec
    overview = read(folder / "summary.json")
    for field, expected in (("version", version), ("lockSha256", lock), ("inputsSha256", inputs),
                            ("legacySha256", replay)):
        equal(overview[field], expected, f"{version} {field}")
    dataset = read(folder / "inputs.json", inputs)
    old = read(folder / "legacy.json", replay)
    lines = dataset["lines"]
    control = dataset["control"]
    sources = [lines] * 3 + [{i: (lang, text) for i, lang, text in old}]
    models = overview["models"]
    equal(len(models), len(PANEL), version + " model count")
    equal({m["index"] for m in models}, PANEL, version + " panel mismatch")
    count = Counter()
    absent = set()
    for model in models:
        index = model["index"]
        tag = f"{version} model {index}"
        equal(model["file"], f"{index}.json", tag + " filename")
        data = read(folder / model["file"], model["sha256"])
        equal(data["index"], index, tag + " index")
        equal(len(data["arms"]), 4, tag + " arm count")
        assignments = [control, control, range(len(lines)), list(sources[3])]
        if model["replayOnly"]:
            check(partial, tag + " replay only")
            assignments[:3] = [[], [], []]
        grades = []
        for k, ids in enumerate(assignments):
            block = f"{index}_{mode}{k}"
            scores = inspect_rows(raster, data["arms"][k], ids, sources[k], block, absent)
            grades.append(scores)
            count.update(scores.values())
        summaries(model, assignments, sources, grades, tag)
    equal(sorted(overview["missing"]), sorted(absent), version + " missing blocks")
    check(not absent or overview["complete"] is False, version + " incorrect completion flag")
    print(f"{version}  checked={sum(count.values())}  same={count[1]}  different={count[0]}  "
          f"null={count[None]}  missing_blocks={len(absent)}  complete={overview['complete']}",
          flush=True)
    return not absent and overview["complete"] is True


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--data", type=Path, default=ROOT / "www/benchmark/217/data",
                        help="directory containing summary.json and follow/")
    parser.add_argument("--partial", action="store_true",
                        help="allow declared missing blocks while still verifying every received row")
    args = parser.parse_args()
    default = ROOT / "ink/DejaVuSans.ttf"
    if not default.exists():
        default = ROOT / "ink/.deps/DejaVuSans.ttf"
    raster = Raster(Path(os.environ.get("BW_FONT", default)))
    raster.controls()
    raster.fingerprint.cache_clear()
    done = [inspect(folder, spec, raster, args.partial)
            for folder, spec in zip((args.data, args.data / "follow"), SERIES, strict=True)]
    check(args.partial or all(done), "incomplete series, use --partial during collection")
    print("OK", "partial mode" if args.partial else "strict mode",
          "· distinct strings", raster.fingerprint.cache_info().misses)


if __name__ == "__main__":
    start = time.perf_counter()
    try:
        main()
    except (ValueError, OSError, TypeError, KeyError, IndexError, RuntimeError) as exc:
        print("FAIL", exc, file=sys.stderr)
        sys.exit(1)
    finally:
        print(f"Elapsed {time.perf_counter() - start:.2f} s")
