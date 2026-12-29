"""Local synthetic ASGI upstream. Run with uvicorn demo:app or demo:marked."""

import asyncio
import json
from beforeword_gateway import BeforewordGateway, TYPES

PARTS = ("I che", "cked the file. Я про", "верил файл. Дока", "зано. before", "word 🪶 e\u0301\r\n")
SOURCE = "".join(PARTS)


def encode(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":")).encode("utf-8")


def chunk(piece, finish=None, index=0):
    choice = {"delta": piece, "index": index, "finish_reason": finish}
    return b"data: " + encode({"id": "fixture", "object": "chat.completion.chunk", "choices": [choice]}) + b"\r\n\r\n"


def answer(source=SOURCE):
    choice = {"message": {"role": "assistant", "content": source}, "index": 0, "finish_reason": "stop"}
    return encode({"id": "fixture", "object": "chat.completion", "choices": [choice]})


DONE = b"data: [DONE]\r\n\r\n"
STREAM = (chunk({"role": "assistant"}) + b"".join(chunk({"content": part}) for part in PARTS)
          + chunk({}, "stop") + DONE)


async def fixture(scope, receive, send):
    if scope["type"] != "http":
        return
    # This demo selects the synthetic stream by URL and ignores the request body.
    stream = scope["path"] == "/stream"
    body = STREAM if stream else answer()
    headers = [(b"content-type", TYPES[stream] + b"; charset=utf-8"), (b"x-fixture", b"private")]
    await send({"type": "http.response.start", "status": 200, "headers": headers})
    for index in range(0, len(body), 13):
        await send({"type": "http.response.body", "body": body[index:index+13], "more_body": True})
        await asyncio.sleep(0)
    await send({"type": "http.response.body", "body": b""})


app = BeforewordGateway(fixture)
marked = BeforewordGateway(fixture, mode="mark")
