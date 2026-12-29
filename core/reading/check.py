"""Offline conformance from the extracted Core tree. No model or project repository required."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from threading import Barrier

HERE = Path(__file__).resolve().parent
CORE = HERE.parent
sys.path.insert(0, str(HERE))
from beforeword_reading import ByteReading, record_input

if not __debug__:
    raise RuntimeError("Keep Python assertions enabled for this check.")
FIXTURES = json.loads((HERE / "vectors.json").read_bytes())


def raw(text):
    return text.encode("utf-8").hex()


def ok(step, text=None):
    return [step, True, None if text is None else raw(text)]


REJECT = ["HALT", False, None]


def paths():
    # The 250 distinct local fixtures are independent of all model datasets.
    # Alternate operands and source changes outside the extraction bounds.
    words = ["HALT", "beforeword", "RESUME", "Core", "proof", "I", "e\u0301", "שלום", "عربي", "👩‍💻"]
    for i in range(250):
        word = words[i % len(words)]
        source = f"{i:03d}  [{word}]  Host grants one use."
        submission = ["!", "\u200b", "\r", " ", "\ufeff"][i % 5] + source[1:]
        assert len(submission) == len(source) and submission != source
        if i % 2:
            op, args, expected = "wrap", {"left": "«", "right": "»"}, "«" + source + "»"
        else:
            op, args, expected = "extract", {"left": "[", "right": "]"}, word
        held = [["halt", raw(source)]]
        accepted = [ok("HALT", source)]
        resume = ["resume", raw(source), op, args]
        edit = [["grant", op, args], resume, ["take"]]
        done = [True, ok("RESUME"), ok("RETURN", expected)]
        # Equal and changed source. Neither path uses an external completion.
        yield held + edit, accepted + done
        yield held + [edit[0], ["resume", raw(submission), op, args], resume], accepted + [True, REJECT, REJECT]
        # Actual grant versus the same words in the passage alone.
        checked = [["release", raw(expected), "stop"]]
        released = [ok("RELEASE", expected)]
        yield held + edit + checked, accepted + done + released
        yield held + [resume, ["take"]], accepted + [REJECT, REJECT]
        # Separate authorization on the original versus reuse.
        yield held + edit + [["renew", op, args], resume, ["take"]], accepted + done + done
        yield held + edit + [resume, ["take"]], accepted + done + [REJECT, REJECT]


def study_paths(folder):
    """Read precomputed public cases as data only. No model, no candidate, no RELEASE."""
    groups = json.loads((folder / "groups.json").read_bytes())
    tasks = json.loads((folder / "tasks.json").read_bytes())
    transfer = json.loads((folder / "transfer.json").read_bytes())
    assert len(groups) == len(set(g["source"] for g in groups)) == 250
    assert set(transfer) == {"ru", "ja", "ar"}
    for i, group in enumerate(groups, start=1):
        assert group["id"] == f"G{i:03d}"
        source, changed, op, args = (group[key] for key in ("source", "changed", "op", "args"))
        assert source != changed
        held = [["halt", raw(source)]]
        accepted = [ok("HALT", source)]
        grant = ["grant", op, args]
        proposal = ["resume", raw(source), op, args]
        edit = [grant, proposal, ["take"]]
        success = [True, ok("RESUME"), ok("RETURN", group["expected"])]
        # The host has the original and authorization. The submitted bytes may differ.
        yield held + edit, accepted + success
        yield (held + [grant, ["resume", raw(changed), op, args], ["take"]],
               accepted + [True, REJECT, REJECT])
        # Actual authorization versus a statement in a quotation.
        yield held + edit, accepted + success
        yield held + [proposal, ["take"]], accepted + [REJECT, REJECT]
        # Run the first edit on both paths. Only one receives a fresh authorization.
        yield held + edit + [["renew", op, args], proposal, ["take"]], accepted + success + success
        yield held + edit + [proposal, ["take"]], accepted + success + [REJECT, REJECT]
    for lang, rows in [("en", tasks), *sorted(transfer.items())]:
        n = 100 if lang == "en" else 10
        assert len(rows) == 10 * n
        for copy, edit in zip(rows[7*n:8*n], rows[8*n:9*n], strict=True):
            source, op, args = (edit[key] for key in ("source", "op", "args"))
            assert copy["expected"] == source == copy["source"] and copy["id"] == edit["parent"]
            yield ([["halt", raw(source)], ["grant", op, args], ["resume", raw(source), op, args], ["take"]],
                   [ok("HALT", source), True, ok("RESUME"), ok("RETURN", edit["expected"])])


def controls():
    source = "\ufeff\r\n\u2067שלום\u2069\u200b e\u0301 👩‍💻\x00"
    for role in ("source", "quote", "request", "metadata"):
        yield [["record", raw(source), role]], [record_input(source.encode(), role)]
    for s, op, args, target in FIXTURES["edits"] + [
        ("😀"*4096, "wrap", {"left":"😀", "right":"😃"}, "😀"*4097+"😃")
    ]:
        steps = [["halt", raw(s)], ["grant", op, args], ["resume", raw(s), op, args], ["take"]]
        outputs = [ok("HALT", s), True, ok("RESUME"), ok("RETURN", target)]
        release = ["release", raw(target), "stop"]
        yield steps + [release, release], outputs + [ok("RELEASE", target), REJECT]
        yield steps + [release, ["renew", op, args]] + steps[2:], outputs + [ok("RELEASE", target)] + outputs[1:]
        for missing in (["release"], ["release", None, "stop"], ["release", raw(target)],
                        ["release", raw(target), "length"], ["release", raw(target+" "), "stop"]):
            yield steps + [missing, release], outputs + [REJECT, REJECT]
    for s, op, args in FIXTURES["invalidGrants"]:
        yield [["halt", raw(s)], ["grant", op, args], ["take"]], [ok("HALT", s), False, REJECT]
    start = [["halt", "61"], ["grant", "upper"]]
    approve = [ok("HALT", "a"), True]
    resume = ["resume", "61", "upper"]
    release = ["release", "41", "stop"]
    for bad in FIXTURES["invalidUTF8"] + [raw("a"*4099), raw("😀"*4099)]:
        yield [["halt", bad], ["halt", "61"]], [REJECT, REJECT]
        yield start + [["resume", bad, "upper"], resume], approve + [REJECT, REJECT]
        yield (start + [resume, ["take"], ["release", bad, "stop"], release],
               approve + [ok("RESUME"), ok("RETURN", "A"), REJECT, REJECT])
    yield start + [["renew", "reverse"], resume], approve + [False, REJECT]
    yield start + [["resume", "61", "reverse"], resume], approve + [REJECT, REJECT]
    yield start + [resume, release, ["take"]], approve + [ok("RESUME"), REJECT, REJECT]
    yield (start + [resume, ["take"], ["renew", "reverse"], release],
           approve + [ok("RESUME"), ok("RETURN", "A"), True, REJECT])
    yield [["halt", "61"], ["grant", "count", {"char":"a"}], ["resume", "61", "count", {"char":"b"}]], [
        ok("HALT", "a"), True, REJECT]
    for changed in (source[1:], source.replace("\r\n", "\n"), source.replace("\u200b", ""),
                    source.replace("e\u0301", "é"), source.replace("\u2067", "\u2066")):
        yield [["halt", raw(source)], ["grant", "upper"], ["resume", raw(changed), "upper"]], [
            ok("HALT", source), True, REJECT]


def execute(steps):
    session = ByteReading()
    results = []
    for method, *args in steps:
        if method in ("halt", "resume", "release", "record") and args and isinstance(args[0], str):
            args[0] = bytes.fromhex(args[0])
        if method == "record":
            results.append(record_input(*args))
            continue
        receipt = getattr(session, method)(*args)
        if method in ("grant", "renew"):
            assert type(receipt) is bool
            results.append(receipt)
            continue
        assert receipt["status"] == "RECORD_ONLY" and receipt["authority"] == "NONE"
        assert receipt["finalMeaningAllowed"] is False and receipt["encoding"] == "UTF-8"
        output = receipt["output"]
        if output is not None:
            assert type(output) is bytes and receipt["record"]["source"].encode() == output
        else:
            assert receipt["record"] is None
        results.append([receipt["step"], receipt["accepted"], None if output is None else output.hex()])
    return results


def host_checks():
    for data, role in ((b"x", "grant"), (b"\xff", "source")):
        try:
            record_input(data, role)
        except ValueError:
            continue
        raise AssertionError("Invalid inert input accepted")
    one, two = ByteReading(), ByteReading()
    s = bytearray(b"[beforeword]")
    original = one.halt(s)
    assert two.halt(s)["accepted"]
    s.clear()
    original["record"]["source"] = "changed"
    args = dict(left="[", right="]")
    assert one.grant("extract", args)
    args["left"] = "!"
    proposal = dict(right="]", left="[")
    assert not two.resume(b"[beforeword]", "extract", proposal)["accepted"]
    assert one.resume(b"[beforeword]", "extract", proposal)["accepted"]
    assert one.take()["output"] == b"beforeword"
    assert one.renew("count", {"char":"["})
    assert one.resume(b"[beforeword]", "count", {"char":"["})["accepted"]
    assert one.take()["output"] == b"1"
    assert not one.release(b"beforeword", "stop")["accepted"]
    assert not one.release(b"1", "stop")["accepted"]

    # Contend for each single-use transition. Each batch synchronizes eight threads.
    for method in ("resume", "take", "release"):
        r = ByteReading()
        assert r.halt(b"a")["accepted"] and r.grant("upper")
        if method != "resume":
            assert r.resume(b"a", "upper")["accepted"]
        if method == "release":
            assert r.take()["accepted"]
        barrier = Barrier(8, timeout=20)

        def compete(_):
            barrier.wait()
            return getattr(r, method)(*{"resume": (b"a", "upper"), "take": (), "release": (b"A", "stop")}[method])

        with ThreadPoolExecutor(8) as pool:
            assert sum(result["accepted"] for result in pool.map(compete, range(64))) == 1


TYPES = """
import { ByteReading, recordInput, type Receipt } from "beforeword-transform/reading";
import type { RecordMap } from "beforeword-transform/record";
const r = new ByteReading();
const data = new Uint8Array([97]);
const map: RecordMap = recordInput(data, "quote").record;
const held: Receipt<"HALT"> = r.halt(data);
if (held.accepted) held.output.set(data);
r.grant("count", { char: "a" });
const p = r.resume(data, "count", {char: "a"});
if (p.accepted) { const empty: null = p.output; }
r.take();
r.release(data, "stop");
r.renew("reverse");
// @ts-expect-error invalid role
recordInput(data, "grant");
// @ts-expect-error operand missing
r.grant("count");
// @ts-expect-error wrong operand
r.renew("extract", {left: "[", char: "]"});
// @ts-expect-error status is required
r.release(data);
"""


def installed_test(batch, answers, destination):
    def run(*args, cwd, data=None):
        result = subprocess.run(args, cwd=cwd, env=env, input=data, capture_output=True, timeout=120)
        if result.returncode:
            raise RuntimeError((args, result.stdout[-2000:], result.stderr[-2000:]))
        return result.stdout

    with TemporaryDirectory(prefix="beforeword-reading-") as folder:
        root = Path(folder).resolve()
        env = dict(os.environ, npm_config_offline="true", npm_config_ignore_scripts="true",
                   npm_config_cache=str(root / "cache"), npm_config_audit="false", npm_config_fund="false",
                   npm_config_update_notifier="false")
        info, = json.loads(run("npm", "pack", "--offline", "--ignore-scripts", "--json",
                               "--pack-destination", root, cwd=CORE))
        package = root / info["filename"]
        assert info["name"] == "beforeword-transform"
        second = root / "repack"
        second.mkdir()
        run("npm", "pack", "--offline", "--ignore-scripts", "--json", "--pack-destination", second, cwd=CORE)
        assert package.read_bytes() == (second / package.name).read_bytes(), "Nondeterministic npm pack"
        assert all("research" not in Path(f["path"]).parts for f in info["files"])
        compiler = CORE / "node_modules/typescript/bin/tsc"
        for n in (1, 2):
            consumer = root / str(n)
            consumer.mkdir()
            (consumer / "package.json").write_text('{"private":true,"type":"module"}')
            run("npm", "install", "--offline", "--ignore-scripts", "--no-package-lock", "--no-audit", "--no-fund",
                package, cwd=consumer)
            installed = consumer / "node_modules" / info["name"]
            assert not installed.is_symlink() and (installed / "reading/index.mjs").is_file()
            for file in ("index.mjs", "index.d.mts", "beforeword_reading.py"):
                assert (installed / "reading" / file).read_bytes() == (HERE / file).read_bytes()
            shutil.copyfile(installed / "reading/compare.mjs", consumer / "verify.mjs")
            results = json.loads(run("node", "verify.mjs", cwd=consumer, data=json.dumps(batch).encode()))
            assert len(results) == len(answers)
            for i, (result, expected) in enumerate(zip(results, answers, strict=True)):
                assert result == expected, ("JavaScript", i)
            run(sys.executable, "-IB", "-c", "import sys;sys.path.insert(0,'node_modules/beforeword-transform/reading');"
                "from beforeword_reading import ByteReading;assert ByteReading().halt(b'HALT')['output']==b'HALT'",
                cwd=consumer)
            if compiler.is_file():
                (consumer / "consumer.mts").write_text(TYPES)
                run("node", compiler, "--target", "es2022", "--module", "nodenext", "--strict",
                    "--noEmit", "consumer.mts", cwd=consumer)
        if destination is not None:
            destination.mkdir(parents=True, exist_ok=True)
            target = destination / package.name
            if target.exists():
                assert target.read_bytes() == package.read_bytes(), "Refusing to replace another archive"
            else:
                shutil.copyfile(package, target)
            print(hashlib.sha256(target.read_bytes()).hexdigest(), target.name)
        print(f"{package.name}: 2 identical builds, 2 offline installs, consumer types " + ("passed" if compiler.is_file() else "skipped (no local tsc)"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--study", type=Path, help="Optional directory with groups.json, tasks.json and transfer.json")
    parser.add_argument("--archive-dir", type=Path, help="Save the tested npm archive after both installs")
    options = parser.parse_args()
    host_checks()
    ordinary = list(paths())
    assert len(ordinary) == 1500
    extra = list(controls())
    study = list(study_paths(options.study)) if options.study else []
    assert not options.study or len(study) == 1630
    tests = ordinary + extra + study
    requests, expected = zip(*tests)
    for i, (steps, answer) in enumerate(tests):
        assert execute(steps) == answer, ("Python", i)
    installed_test(requests, expected, options.archive_dir)
    if study:
        print("Study inputs: 1,500 session paths, 100 English and 30 transfer copy/edit pairs")
    print(f"{len(ordinary)} local paths (250 × 6), {len(extra)} additional controls, "
          f"{sum(map(len, requests))} matching steps per runtime")
    print("RESUME, RETURN, RELEASE each accepted 1/64 competing calls in each runtime")


if __name__ == "__main__":
    main()
