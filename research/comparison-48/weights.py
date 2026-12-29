"""Public GGUF downloader for Python 3.12 + curl. No CLI credentials required.

download(model) returns the absolute first shard path. Its parent is a new
private directory under cwd. The caller removes that directory after use.
"""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
from threading import Event
from urllib.parse import urlsplit, unquote
import os
import re
import shutil
import subprocess as sp
import tempfile

WORKERS = 12
CHUNK = 256 * 1024**2
BLOCK = 2 * 1024**2
MILESTONE = 10_000_000_000


def _headers(pipe):
    # curl --include sends intermediate redirect headers too. Never log them.
    for _ in range(10):
        line = pipe.readline(8192)
        if not line.startswith(b"HTTP/"):
            return 0, b""
        fields = line.split()
        if len(fields) < 2 or not fields[1].isdigit():
            return 0, b""
        status = int(fields[1])
        tunnel = status == 200 and b"connection established" in line.lower()
        span = b""
        for _ in range(200):
            line = pipe.readline(65536)
            if line in (b"\r\n", b"\n"):
                break
            if not line or not line.endswith(b"\n"):
                return 0, b""
            if line.lower().startswith(b"content-range:"):
                span = line.split(b":", 1)[1].strip().lower()
        else:
            return 0, b""
        if not (tunnel or 100 <= status < 200 or 300 <= status < 400):
            return status, span
    return 0, b""


def _fetch(url, fd, first, end, size, stop, attempts=5):
    expected = f"bytes {first}-{end-1}/{size}".encode()
    cmd = ["curl", "--disable", "--silent", "--location", "--fail", "--include",
           "--proto", "=https", "--proto-redir", "=https",
           "--globoff", "--max-redirs", "7", "--connect-timeout", "10",
           "--max-time", "85", "--speed-time", "18", "--speed-limit", "131072",
           "--range", f"{first}-{end-1}", "--max-filesize", str(max(16384, end-first)), "--", url]
    for attempt in range(attempts):
        if stop.is_set():
            raise RuntimeError("cancelled")
        pos = first
        with sp.Popen(cmd, stdout=sp.PIPE, stderr=sp.DEVNULL) as proc:
            try:
                code, content_range = _headers(proc.stdout)
                if code == 206 and content_range == expected:
                    while pos < end and not stop.is_set():
                        block = proc.stdout.read(min(BLOCK, end - pos))
                        if not block:
                            break
                        view = memoryview(block)
                        while view:
                            n = os.pwrite(fd, view, pos)
                            if not n:
                                raise OSError("short disk write")
                            pos += n
                            view = view[n:]
                    if pos == end and not proc.stdout.read(1) and proc.wait() == 0:
                        return end - first
            finally:
                if proc.poll() is None:
                    proc.kill()
        if code in (401, 404, 410, 416):
            break
        if attempt + 1 < attempts and stop.wait(2**attempt):
            break
    raise RuntimeError(f"range {first}-{end-1} failed, HTTP {code}, curl {proc.returncode}")


def _part(p):
    url = p["url"]
    info = urlsplit(url)
    if info.scheme != "https" or info.hostname != "huggingface.co" or info.username or info.password:
        raise ValueError("expected a public Hugging Face resolve URL")
    name = Path(p.get("file") or p.get("filename") or unquote(info.path)).name
    size, digest = p["size"], p["sha256"].lower()
    if not re.fullmatch(r"[A-Za-z0-9_.+-]+\.gguf", name, re.I):
        raise ValueError("invalid GGUF filename")
    if type(size) is not int or size <= 0 or not re.fullmatch("[a-f0-9]{64}", digest):
        raise ValueError("expected a pinned file size and SHA-256")
    return name, url, size, digest


def download(m):
    parts = sorted(_part(p) for p in (m.get("parts") or [m]))
    if len({p[0] for p in parts}) != len(parts):
        raise ValueError("duplicate GGUF filename")
    total = sum(p[2] for p in parts)
    if "size" in m and m["size"] != total:
        raise ValueError("incomplete shard set")
    if len(parts) > 1:
        for i, (name, _, _, _) in enumerate(parts, 1):
            if not name.lower().endswith(f"-{i:05d}-of-{len(parts):05d}.gguf"):
                raise ValueError("invalid GGUF shard sequence")
    if shutil.disk_usage(".").free < total:
        raise OSError("not enough space for model")
    dest = Path(tempfile.mkdtemp(dir=os.getcwd(), prefix="bw-model-"))
    stop = Event()
    handles, work = [], []
    pool = ThreadPoolExecutor(max_workers=WORKERS)
    success = False
    try:
        print("WEIGHTS_START", len(parts), total, flush=True)
        for name, url, size, digest in parts:
            fd = os.open(dest / name, os.O_RDWR | os.O_CREAT | os.O_EXCL, 0o600)
            handles.append(fd)
            os.ftruncate(fd, size)
            jobs = [pool.submit(_fetch, url, fd, off, min(off+CHUNK, size), size, stop)
                    for off in range(0, size, CHUNK)]
            work.append((fd, size, digest, jobs))
        # Hash in byte order while other ranges continue writing.
        done, report_at = 0, MILESTONE
        for index, (fd, size, digest, jobs) in enumerate(work, 1):
            actual = sha256()
            pos = 0
            for job in jobs:
                end = pos + job.result()
                while pos < end:
                    block = os.pread(fd, min(BLOCK, end - pos), pos)
                    if not block:
                        raise OSError("short disk read")
                    actual.update(block)
                    pos += len(block)
                    done += len(block)
                if done >= report_at:
                    print("WEIGHTS_PROGRESS", done, total, flush=True)
                    report_at += MILESTONE
            if pos != size or os.fstat(fd).st_size != size or actual.hexdigest() != digest:
                raise ValueError(f"GGUF shard {index} size or SHA-256 mismatch")
            print("WEIGHTS_VERIFIED", index, size, digest, flush=True)
        success = True
        return str(dest / parts[0][0])
    finally:
        stop.set()
        pool.shutdown(wait=True, cancel_futures=True)
        for fd in handles:
            os.close(fd)
        if not success:
            shutil.rmtree(dest, ignore_errors=True)
