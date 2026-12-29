# Beforeword · ASGI gateway

[Русский](README.ru.md)

An opt-in response boundary for text-only OpenAI-compatible Chat Completions over HTTP. Wrap a trusted local ASGI app using Python 3.11+ and asyncio. No provider, credentials, prompt injection or model call is needed for the demo.

## Try both policies

Run these commands in this directory. The first test uses only the standard library. With uvicorn installed, the second also opens an ephemeral loopback socket.

```sh
python3 -IB test_gateway.py -v
python3 -IB test_gateway.py -v --http
python3 -m uvicorn demo:app --host 127.0.0.1 --port 8765 --lifespan off --no-access-log
```

In another terminal, request synthetic JSON and SSE. The demo selects the fixture by URL. It ignores the request body.

```sh
curl -i -X POST http://127.0.0.1:8765/v1/chat/completions
curl -i -X POST http://127.0.0.1:8765/stream
```

Both calls return HTTP 403, `X-Beforeword-Status: HALT` and a fixed local error. Stop that server, run the following command and repeat the same requests.

```sh
python3 -m uvicorn demo:marked --host 127.0.0.1 --port 8765 --lifespan off --no-access-log
```

Both calls now return HTTP 200, `X-Beforeword-Status: RECORD_ONLY` and `X-Beforeword-Forms: checked-file-en,checked-file-ru,proved-ru,beforeword`. The original UTF-8 body is sent byte for byte in one response after inspection. SSE framing remains intact. Progressive delivery is intentionally disabled.

## Connect a local ASGI application

Copy `beforeword_gateway.py` beside the existing entry point. For a local LiteLLM proxy exposing an ASGI object, apply the same wrapper to that object. Replace the example import with the configured local module. Expose only the intended HTTP route behind this boundary and keep the original endpoint private.

```python
from local_service import app as chat_app
from beforeword_gateway import BeforewordGateway

app = BeforewordGateway(chat_app, mode="hold", max_bytes=262144, max_active=8, timeout=30)
```

Every HTTP route served by this wrapper gets the same policy, including health and admin routes if mounted there. Non-HTTP ASGI scopes pass through. Keep authentication, request size limits and access control at the host. A wrapped service can still call a provider, incur costs and execute actions. Holding a response does not reverse them. Tests use a synthetic upstream and uvicorn/h11 on loopback. No live LiteLLM or provider compatibility is claimed.

## Policy and limits

- The default `hold` withholds every valid completion, including text with zero matches. Only a host configured with `mode="mark"` releases valid bodies, including matched forms. The client cannot opt into release. Any request bearing `X-Beforeword-Status` or `Expect` stops before the app. An upstream `HALT` also blocks release.
- Both policies wait for the complete application return, final body event and validation. No upstream header or body event is sent onward before the decision. A fresh header set replaces upstream headers in both modes. Ordinary application failures, malformed, unsupported or oversized responses return a fixed 502 HALT. Invalid request headers give 400, policy holds 403, saturation 503 and cooperative timeout 504. Transport disconnects can prevent delivery of the local error.
- Accepted responses use HTTP 200 and uncompressed UTF-8 `application/json` or `text/event-stream`. Only assistant text in `choices[].message.content` or joined `choices[].delta.content` is inspected. Each choice must end in `stop`. The SSE profile accepts `data:` fields, LF or CRLF blank separators, an optional final usage chunk and a terminal `[DONE]` with its blank line. Incomplete streams, content after stop, duplicate JSON keys, invalid UTF-8, active tools, audio, unsupported deltas and partial completions are withheld. Other metadata may pass through in marked bodies without text inspection.
- The raw response buffer is fixed at 262,144 bytes per request by default, configurable up to 1 MiB. Eight slots per instance by default, at most 64. Also bounded are headers (128 fields and 16 KiB), send calls (65,536), choices (16), SSE events (4,096) and elapsed time (default 30 seconds). Decoded text, parser objects and the wrapped app need additional memory. Use process limits for total RSS. Timeouts require cooperative asyncio code.

## What a tag means

The four case-insensitive patterns cover “I checked the file”, “Я проверил файл” or “Я проверила файл”, “Доказано” and “beforeword”. They use Unicode word boundaries and flexible whitespace. A quotation or a denial can match. No tag establishes an event, falsehood or proof. A missing tag says nothing about other forms. All learned words, including Beforeword and these labels, have the same scope. This small list only illustrates how to locate written forms.

```python
from beforeword_gateway import find_forms

source = "🪶 e\u0301\r\n«Я проверил файл». Beforeword"
for span in find_forms(source):
    assert source[span["start"]:span["end"]] == span["source"]
    print(span)
```

Offsets count Unicode code points from zero, with the end excluded. The local matcher applies no normalization. The middleware sends only tag names and keeps no log of the text.
