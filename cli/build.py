"""Build the offline beforeword CLI from the surrounding checkout, without npm."""
import argparse
import gzip
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import tarfile
import zlib

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
VERSION = "2.0.0-rc.2"
SOURCE = "https://github.com/beforeword/protocol/tree/961660023c3912d03f1d8b7c0b5f0a6604c6185c"
DOI = "https://doi.org/10.5281/zenodo.25745761"
TAR_SHA256 = "b1e78c7e0689e47bd9c8b580468771595afe8eb1e2bd07e1255de6ffc4e396d3"
GZIP_SHA256 = "6cf8510425996272cd172e7760fefe934110d7928e770b3edd722b500b98632d"
# The order of this list is also the order of entries in SOURCE.json.
MODULES = (
    "core/LICENSE", "core/dist/record.d.ts", "core/dist/index.js",
    "core/dist/index.d.ts", "core/dist/record.js", "core/guard/gate.d.ts",
    "core/guard/gate.js", "guard/host.mjs",
)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def require(ok, message):
    if not ok:
        raise ValueError(message)


def project():
    inventory = {}
    for line in (ROOT / "SHA256SUMS").read_text("utf-8").splitlines():
        digest, name = line.split("  ", 1)
        require(name not in inventory, "Duplicate source name " + name)
        inventory[name] = digest
    used = {}

    def read(name):
        data = (ROOT / name).read_bytes()
        require(sha(data) == inventory.get(name), "Changed or unlisted input " + name)
        used[name] = inventory[name]
        return data

    def rows(name):
        table = {}
        for line in read(name).splitlines():
            row = json.loads(line)
            require(row["id"] not in table, "Duplicate ID in " + name)
            table[row["id"]] = row
        return table

    files = {name: read(name) for name in MODULES}
    languages = json.loads(read("benchmark/manifest.json"))["languages"]
    require(len(languages) == len(set(languages)) == 25, "Expected 25 editions")
    models = json.loads(read("results/comparison/versions.json"))["models"]
    captures = {models[m]: rows(f"results/comparison/runs/{m}/machine.jsonl")
                for m in ("gpt", "mini")}
    cases = []
    for language in languages:
        keys = rows(f"benchmark/expanded/keys/{language}.jsonl")
        pair = sorted((k for k in keys.values() if k.get("pair") == "P23"),
                      key=lambda k: k["side"])
        require([k["side"] for k in pair] == [0, 1], "Incomplete P23 in " + language)
        prompts = rows(f"benchmark/expanded/prompts/{language}.jsonl")
        for key in pair:
            uid = key["id"]
            prompt = prompts[uid]["prompt"]
            require(sha(prompt.encode()) == key["prompt_sha256"], "Prompt mismatch " + uid)
            observations = {}
            for model, capture in captures.items():
                reply = capture[uid]
                require(reply["reported_model"] == model, "Model mismatch " + uid)
                observations[model] = {k: reply[k] for k in
                                       ("answer", "status", "finish_reason", "run_id")}
            cases.append(dict(lang=language, id=uid, side=key["side"], key=key["label"],
                              prompt=prompt, observations=observations))

    metadata = dict(release=VERSION, source=SOURCE, archive=DOI, input_sha256=used)
    files["P23.json"] = (json.dumps(cases, ensure_ascii=False, separators=(",", ":")) + "\n").encode()
    files["SOURCE.json"] = (json.dumps(metadata, indent=2) + "\n").encode()
    # Preserve the original source manifest. The package inventory also covers
    # the release-level notice and the separately supplied CLI templates.
    files["LICENSE.md"] = (ROOT / "LICENSE.md").read_bytes()
    for name in ("README.md", "cli.mjs", "cli.test.mjs", "package.json"):
        files[name] = (HERE / "template" / name).read_bytes()
    return files


def pack(files):
    order = sorted(files, key=PurePosixPath)
    checksums = "".join(f"{sha(files[n])}  {n}\n" for n in order).encode()
    stream = io.BytesIO()
    with tarfile.open(fileobj=stream, mode="w", format=tarfile.USTAR_FORMAT) as tar:
        for name in order + ["SHA256SUMS"]:
            payload = files[name] if name in files else checksums
            header = tarfile.TarInfo("package/" + name)
            header.mode = 0o755 if name == "cli.mjs" else 0o644
            header.size = len(payload)
            tar.addfile(header, io.BytesIO(payload))
    raw = stream.getvalue()
    require(sha(raw) == TAR_SHA256, "Unexpected package content or USTAR metadata")
    stream = io.BytesIO()
    with gzip.GzipFile(filename="", mode="wb", fileobj=stream, mtime=0, compresslevel=9) as gz:
        gz.write(raw)
    return stream.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True, help="directory for the tarball and digest")
    args = parser.parse_args()
    try:
        payload = pack(project())
        target = args.out / f"beforeword-protocol-{VERSION}.tgz"
        checksum = target.with_suffix(".tgz.sha256")
        digest = sha(payload)
        line = f"{digest}  {target.name}\n"
        args.out.mkdir(parents=True, exist_ok=True)
        require(not target.exists() and not checksum.exists(), "Choose a fresh output directory")
        with target.open("xb") as f:
            f.write(payload)
        with checksum.open("xb") as f:
            f.write(line.encode("ascii"))
        print(line.rstrip())
        print("Verified USTAR", TAR_SHA256, "· zlib", zlib.ZLIB_RUNTIME_VERSION)
        if digest != GZIP_SHA256:
            print("Compressed bytes differ from the reference. The uncompressed tar matches.")
    except (ValueError, KeyError, OSError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
