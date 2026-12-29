"""Buffered ASGI response policy for text-only Chat Completions. Python 3.11+."""

from __future__ import annotations

import asyncio
import json
import math
import re
from heapq import merge
from threading import BoundedSemaphore
from time import monotonic

STATUS = b"x-beforeword-status"
FORMS = (
    ("checked-file-en", re.compile(r"\bI\s+checked\s+the\s+file\b", re.I)),
    ("checked-file-ru", re.compile(r"\bЯ\s+проверил(?:а)?\s+файл\b", re.I)),
    ("proved-ru", re.compile(r"\bДоказано\b", re.I)),
    ("beforeword", re.compile(r"\bbeforeword\b", re.I)),
)
TYPES = (b"application/json", b"text/event-stream")
HEADER_LIMIT = 16_384
MAX_EVENTS = 4_096
MAX_CHOICES = 16
HALT_BODY = b'{"error":{"message":"Response withheld.","type":"beforeword","code":"HALT"}}'


def find_forms(text: str):
    """Yield exact source spans with half-open Unicode code point offsets."""
    def spans(tag, pattern):
        for match in pattern.finditer(text):
            yield {"form": tag, "start": match.start(), "end": match.end(), "source": match.group()}

    yield from merge(*(spans(*entry) for entry in FORMS), key=lambda span: span["start"])


def require(test):
    if not test:
        raise ValueError("Unsupported or incomplete response")


def unique(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs))
    return obj


def invalid_number(value):
    raise ValueError("Non-finite number")


def unpack(text):
    row = json.loads(text, object_pairs_hook=unique, parse_constant=invalid_number)
    require(type(row) is dict and "error" not in row)
    # Reject unpaired surrogate escapes, non-finite numbers and oversized structures.
    validate(row, 0)
    return row


def validate(value, depth):
    require(depth <= 24)
    if type(value) is str:
        value.encode("utf-8", "strict")
    elif type(value) is float:
        require(math.isfinite(value))
    elif type(value) is dict:
        require(len(value) <= 256)
        for name, item in value.items():
            name.encode("utf-8", "strict")
            validate(item, depth + 1)
    elif type(value) is list:
        require(len(value) <= 4096)
        for item in value:
            validate(item, depth + 1)


def events(text):
    # Accept a narrow SSE profile. Split on LF and CRLF only, never U+2028.
    text = text.removeprefix("\ufeff").replace("\r\n", "\n")
    require("\r" not in text and text.endswith("\n\n") and text.count("\n") <= MAX_EVENTS * 4)
    fields, done, count = [], False, 0
    for line in text.split("\n")[:-1]:
        if line:
            require(not done and line.startswith("data:") and len(fields) < 256)
            fields.append(line[5:].removeprefix(" "))
        elif fields:
            payload = "\n".join(fields)
            fields.clear()
            count += 1
            require(count <= MAX_EVENTS)
            if payload == "[DONE]":
                done = True
            else:
                yield unpack(payload)
    require(done and not fields)


def inspect_response(body: bytes, media: bytes) -> tuple[str, ...]:
    """Read every choice until its terminal stop. Never expose unparsed bytes."""
    require(media in TYPES)
    text = body.decode("utf-8", "strict")
    stream = media == TYPES[1]
    chunks = events(text) if stream else (unpack(text),)
    texts, ended, usage = {}, set(), False
    completion_id = None
    for chunk in chunks:
        require(not usage)
        kind = "chat.completion.chunk" if stream else "chat.completion"
        require(chunk.get("object", kind) == kind)
        if "id" in chunk:
            require(type(chunk["id"]) is str and completion_id in (None, chunk["id"]))
            completion_id = chunk["id"]
        choices = chunk.get("choices")
        require(type(choices) is list and len(choices) <= MAX_CHOICES)
        if not choices:
            require(stream and ended and ended == set(texts) and type(chunk.get("usage")) is dict)
            usage = True
            continue
        seen = set()
        for choice in choices:
            require(type(choice) is dict and "error" not in choice)
            index = choice.get("index", 0 if len(choices) == 1 else None)
            require(type(index) is int and 0 <= index < MAX_CHOICES and index not in ended and index not in seen)
            seen.add(index)
            require("text" not in choice and ("message" if stream else "delta") not in choice)
            piece = choice.get("delta" if stream else "message")
            require(type(piece) is dict and piece.get("role", "assistant") == "assistant")
            # Restrict the accepted payload to the inspected text channel.
            for key, value in piece.items():
                if key not in ("role", "content"):
                    require(key in ("refusal", "tool_calls", "function_call", "audio", "annotations",
                                    "reasoning_content", "provider_specific_fields") and
                            (value is None or value == []))
            content = piece.get("content")
            require(type(content) is str or (stream and content is None))
            pieces = texts.setdefault(index, [])
            if content is not None:
                pieces.append(content)
            finish = choice.get("finish_reason")
            require(finish == "stop" or (stream and finish is None))
            if finish == "stop":
                require(pieces)
                ended.add(index)
    require(texts and ended == set(texts) == set(range(len(texts))))
    found = set()
    for parts in texts.values():
        value = "".join(parts)
        for tag, pattern in FORMS:
            if pattern.search(value):
                found.add(tag)
    return tuple(tag for tag, _ in FORMS if tag in found)


def headers(items):
    total = 0
    result = {}
    for index, (name, value) in enumerate(items):
        require(index < 128 and type(name) is bytes and type(value) is bytes)
        total += len(name) + len(value)
        require(total <= HEADER_LIMIT and b"\r" not in value and b"\n" not in value)
        name = name.lower()
        if name in (b"content-type", b"content-encoding", b"content-length", b"expect", STATUS):
            require(name not in result)
            result[name] = value.strip().lower()
    return result


class Buffer:
    """One request. No upstream event is passed to the server's send function."""

    def __init__(self, limit, deadline):
        self.data = bytearray(limit)
        self.limit = limit
        self.deadline = deadline
        self.size = self.calls = 0
        self.media = None
        self.length = None
        self.done = self.failed = False

    async def send(self, event):
        # A caught send exception must still invalidate the entire response.
        try:
            self.calls += 1
            require(not self.failed and not self.done and self.calls <= 65_536 and monotonic() < self.deadline)
            if event["type"] == "http.response.start":
                require(self.media is None and type(event["status"]) is int and event["status"] == 200 and not event.get("trailers"))
                h = headers(event.get("headers", ()))
                require(STATUS not in h or h[STATUS] == b"record_only")
                require(h.get(b"content-encoding", b"identity") == b"identity")
                parts = h[b"content-type"].split(b";")
                require(parts[0].strip() in TYPES and len(parts) <= 2)
                if len(parts) == 2:
                    require(parts[1].strip() in (b"charset=utf-8", b'charset="utf-8"'))
                self.media = parts[0].strip()
                if b"content-length" in h:
                    raw = h[b"content-length"]
                    require(raw.isdigit() and len(raw) <= 10 and int(raw) <= self.limit)
                    self.length = int(raw)
                return
            require(event["type"] == "http.response.body" and self.media is not None)
            part = event.get("body", b"")
            require(type(part) is bytes and len(part) <= self.limit - self.size)
            stop = self.size + len(part)
            self.data[self.size:stop] = part
            self.size = stop
            more = event.get("more_body", False)
            require(type(more) is bool)
            self.done = not more
        except Exception:
            self.failed = True
            raise

    def complete(self):
        require(not self.failed and self.done and self.size and self.length in (None, self.size))
        result = bytes(memoryview(self.data)[:self.size])
        self.data = None
        return result


async def emit(send, status, media, body, forms=()):
    status_header = b"HALT" if status != 200 else b"RECORD_ONLY"
    values = [(b"content-type", media), (b"content-length", str(len(body)).encode()),
              (b"cache-control", b"no-store"), (STATUS, status_header)]
    if status == 200:
        values.append((b"x-beforeword-forms", ",".join(forms).encode() or b"none"))
    await send({"type": "http.response.start", "status": status, "headers": values})
    await send({"type": "http.response.body", "body": body, "more_body": False})


class BeforewordGateway:
    """Explicitly wrap an ASGI app. Every HTTP response is held by default."""

    def __init__(self, app, *, mode="hold", max_bytes=262144, max_active=8, timeout=30.0):
        if mode not in ("hold", "mark"):
            raise ValueError("Select hold or mark")
        if type(max_bytes) is not int or not 1 <= max_bytes <= 2**20:
            raise ValueError("Invalid response limit")
        if type(max_active) is not int or not 1 <= max_active <= 64:
            raise ValueError("Invalid concurrency limit")
        if type(timeout) not in (int, float) or not 0 < timeout <= 600:
            raise ValueError("Invalid timeout")
        self.app, self.mode, self.limit, self.timeout = app, mode, max_bytes, timeout
        self.slots = BoundedSemaphore(max_active)

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)
        if not self.slots.acquire(blocking=False):
            return await emit(send, 503, TYPES[0], HALT_BODY)
        try:
            # Never let a request header relax the host's configured policy.
            try:
                request = headers(scope.get("headers", ()))
            except Exception:
                return await emit(send, 400, TYPES[0], HALT_BODY)
            if STATUS in request or b"expect" in request:
                return await emit(send, 403, TYPES[0], HALT_BODY)
            capture = Buffer(self.limit, monotonic() + self.timeout)
            try:
                async with asyncio.timeout(self.timeout):
                    await self.app(scope, receive, capture.send)
                body = capture.complete()
                forms = inspect_response(body, capture.media)
                require(monotonic() < capture.deadline)
            except TimeoutError:
                return await emit(send, 504, TYPES[0], HALT_BODY)
            except Exception:
                return await emit(send, 502, TYPES[0], HALT_BODY)
            if self.mode == "hold":
                return await emit(send, 403, TYPES[0], HALT_BODY)
            return await emit(send, 200, capture.media, body, forms)
        finally:
            self.slots.release()
