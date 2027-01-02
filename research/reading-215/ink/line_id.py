"""Independent, local-only fingerprint of one positioned glyph run."""
from functools import lru_cache
from hashlib import sha256
from struct import pack as encode
from threading import Lock

import pack
import freetype as ft
import uharfbuzz as hb

# Independent shaping, raster, and framing. Never hash the original text or glyph IDs.
_face = ft.Face.from_bytes(pack._blob)
_face.set_pixel_sizes(0, pack.PX)
_hb = hb.Font(hb.Face(pack._blob))
_hb.scale = (pack.PX * 64,) * 2
_hb.ppem = (pack.PX,) * 2
_lock = Lock()
_prefix = (b"beforeword-line-1\0ltr/Latn/und\0ft2.13.2/hb15.0.0\0"
           + bytes.fromhex(pack.FONT_SHA256) + encode(">I", pack.PX))


@lru_cache(maxsize=8192)
def _stamp(index):
    _face.load_glyph(index, ft.FT_LOAD_NO_BITMAP | ft.FT_LOAD_NO_HINTING)
    slot = _face.glyph
    slot.render(ft.FT_RENDER_MODE_NORMAL)
    image = slot.bitmap
    if not image.width or not image.rows:
        return None
    if image.pixel_mode != ft.FT_PIXEL_MODE_GRAY or image.pitch < image.width:
        raise RuntimeError("Unexpected bitmap")
    view = memoryview(bytes(image.buffer))
    h = sha256(encode(">II", image.width, image.rows))
    ink = False
    for row in range(image.rows):
        start = row * image.pitch
        pixels = view[start:start + image.width]
        ink |= any(pixels)
        h.update(pixels)
    return (slot.bitmap_left, slot.bitmap_top, h.digest()) if ink else None


def line_id(text):
    """Return a display-specific digest or None. No files or network operations."""
    with _lock, pack._lock:
        if not pack._eligible(text):
            return None
        b = hb.Buffer()
        b.direction = "ltr"
        b.script = "Latn"
        b.language = "und"
        b.add_codepoints(list(map(ord, text)))
        hb.shape(_hb, b)
        x = y = count = 0
        h = sha256(_prefix)
        for info, move in zip(b.glyph_infos, b.glyph_positions, strict=True):
            index = info.codepoint
            if index == 0:
                return None
            stamp = _stamp(index)
            if stamp:
                left, top, digest = stamp
                dx = left + (x + move.x_offset + 32) // 64
                dy = top + (y + move.y_offset + 32) // 64
                h.update(encode(">qq", dx, dy) + digest)
                count += 1
            elif index not in pack._spaces:
                return None
            x += move.x_advance
            y += move.y_advance
        if count == 0:
            return None
        h.update(encode(">Qqq", count, (x + 32) // 64, (y + 32) // 64))
        return h.hexdigest()
