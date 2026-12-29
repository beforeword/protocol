# beforeword · Offline CLI

Run the [reader and P23 replay](template/README.md) with Node.js 20 or later.

```sh
npx --yes https://beforeword.xyz/protocol/files/beforeword-protocol-2.0.0-rc.2.tgz demo
```

## Build from source

Use Python 3.11 or later, with the standard library. From the repository root, choose a fresh output directory. These commands build, test and replay offline.

```sh
python3 -I -B cli/build.py --out local/cli
cd local/cli
tar -xzf beforeword-protocol-2.0.0-rc.2.tgz
node --test package/cli.test.mjs
node package/cli.mjs replay
printf '%s' 'I checked the file.' | node package/cli.mjs guard RECORD_ONLY
```

The controller supplies the operation. With `guard TRUTH` the exit status is 2 and standard output stays empty. A completed empty record exits 0. The CLI reads raw UTF-8 and preserves every byte of an allowed record.

[The builder](build.py) takes the unchanged [core](../core/README.md), [host](../guard/README.md) and P23 rows from the [archived comparison](../results/comparison/README.md). It joins prompts, keys and captured responses by ID. The post hoc example covers two claims in 25 editions for each of two configurations. It makes no new model calls. The package includes the original license notices and a manifest of source hashes.

The reference build used Python 3.12.16 and zlib 1.2.12. The gzip SHA-256 is `6cf8510425996272cd172e7760fefe934110d7928e770b3edd722b500b98632d`. Compression libraries can produce different byte streams. The builder always verifies the uncompressed USTAR SHA-256, `b1e78c7e0689e47bd9c8b580468771595afe8eb1e2bd07e1255de6ffc4e396d3`, before writing the package. No temporary build tree or npm install is needed.
