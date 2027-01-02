"""Two one-line strings at 64 px/em. 1 same, 0 different, None outside coverage."""
from functools import lru_cache
from hashlib import sha256
import json
from os import environ
from pathlib import Path
import sys
from threading import Lock
from unicodedata import bidirectional, category

HERE = Path(__file__).resolve().parent
if (HERE / ".deps").is_dir():
    sys.path.insert(0, str(HERE / ".deps"))
import freetype as ft
import uharfbuzz as hb

FONT_SHA256 = "7da195a74c55bef988d0d48f9508bd5d849425c1770dba5d7bfc6ce9ed848954"
PX = 64
if ft.version() != (2, 13, 2) or hb.version_string() != "15.0.0":
    raise RuntimeError("Expected FreeType 2.13.2 and HarfBuzz 15.0.0")
_path = HERE / "DejaVuSans.ttf"
if not _path.exists():
    _path = HERE / ".deps" / "DejaVuSans.ttf"
_blob = Path(environ.get("BW_FONT", _path)).read_bytes()
if sha256(_blob).hexdigest() != FONT_SHA256:
    raise RuntimeError("Expected the upstream DejaVu Sans Book 2.37 file")
_face = ft.Face.from_bytes(_blob)
_face.set_pixel_sizes(0, PX)
_font = hb.Font(hb.Face(_blob))
_font.scale = PX * 64, PX * 64
_font.ppem = PX, PX
_lock = Lock()
_flags = ft.FT_LOAD_NO_HINTING | ft.FT_LOAD_NO_BITMAP
_spaces = {g for c, g in _face.get_chars() if g and category(chr(c)) == "Zs"}


@lru_cache(maxsize=8192)
def _covered(ch):
    kind = category(ch)
    if kind[0] == "C" or kind in ("Zl", "Zp") or bidirectional(ch) in ("R", "AL", "AN"):
        return False
    cp = ord(ch)
    if cp in (0x034F, 0xFFFD) or 0xFE00 <= cp <= 0xFE0F:
        return False
    gid = _face.get_char_index(cp)
    if not gid:
        return False
    # Inspect contours only. The identical-input path never renders.
    _face.load_glyph(gid, _flags)
    return kind == "Zs" or _face.glyph.outline.n_points > 0


def _eligible(text):
    return (type(text) is str and bool(text) and not text.isspace()
            and all(map(_covered, text)))


@lru_cache(maxsize=8192)
def _mask(gid):
    _face.load_glyph(gid, _flags | ft.FT_LOAD_RENDER)
    slot = _face.glyph
    bitmap = slot.bitmap
    if not bitmap.rows or not bitmap.width:
        return None
    if bitmap.pixel_mode != ft.FT_PIXEL_MODE_GRAY or bitmap.pitch < bitmap.width:
        raise RuntimeError("Unexpected FreeType bitmap")
    raw = bytes(bitmap.buffer)
    if bitmap.pitch != bitmap.width:
        raw = b"".join(raw[i:i + bitmap.width] for i in range(0, len(raw), bitmap.pitch))
    if not any(raw):
        return None
    return slot.bitmap_left, slot.bitmap_top, bitmap.width, bitmap.rows, raw


def _pixel(value):
    return (value + 32) // 64


def _run(text):
    buf = hb.Buffer()
    buf.add_str(text)
    buf.direction, buf.script, buf.language = "ltr", "Latn", "und"
    hb.shape(_font, buf)
    x = y = 0
    marks = []
    for glyph, pos in zip(buf.glyph_infos, buf.glyph_positions, strict=True):
        gid = glyph.codepoint
        if not gid:
            return None
        mask = _mask(gid)
        if mask is None:
            if gid not in _spaces:
                return None
        else:
            left, top, width, height, pixels = mask
            marks.append((_pixel(x + pos.x_offset) + left,
                          _pixel(y + pos.y_offset) + top, width, height, pixels))
        x += pos.x_advance
        y += pos.y_advance
    return (_pixel(x), _pixel(y), marks) if marks else None


def compare(a, b):
    """Compare positioned masks and final pen position under one fixed display setup."""
    with _lock:
        if not _eligible(a) or not _eligible(b):
            return None
        if a == b:
            return 1
        left, right = _run(a), _run(b)
        if left is None or right is None:
            return None
        return int(left == right)


def batch(pairs):
    if type(pairs) is not list:
        raise ValueError("Expected a JSON array")
    return [compare(*pair) if type(pair) is list and len(pair) == 2 else None
            for pair in pairs]


if __name__ == "__main__":
    try:
        if len(sys.argv) != 2:
            raise ValueError()
        data = json.loads(Path(sys.argv[1]).read_bytes().decode("utf-8", errors="strict"))
        print(json.dumps(batch(data), separators=(",", ":")))
    except (OSError, ValueError, RecursionError):
        print("Expected one UTF-8 file of JSON pairs", file=sys.stderr)
        sys.exit(2)
