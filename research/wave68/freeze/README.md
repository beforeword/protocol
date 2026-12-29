# beforeword · First publication of reading instruction 2.6

**Offline verification kit** · Python 3.11+ · Standard library

[First publication](https://github.com/beforeword/protocol/tree/ed0a7a22f2ea776018f1aafdbd154733caa2d534/research/wave68) · [Pinned ZIP](https://codeload.github.com/beforeword/protocol/zip/ed0a7a22f2ea776018f1aafdbd154733caa2d534) · [Original lock](https://raw.githubusercontent.com/beforeword/protocol/ed0a7a22f2ea776018f1aafdbd154733caa2d534/research/wave68/lock.json)

Save the linked ZIP as `freeze.zip` or use an existing local copy. Keep `verify.py` beside `first-publication.json`. Run from this directory. The script makes no network requests, loads no weights and never runs any code from the inspected archive.

```sh
python3 -I -B verify.py freeze.zip
```

The loader checks the seven files in `research/wave68/` at commit `ed0a7a22f2ea776018f1aafdbd154733caa2d534`. The lock itself has SHA-256 digest `17485c667f7898ade390b6fd8a93c68bc577ade1ad9ab6c047154e15e9225f3d`. Its eleven entries cover six adjacent files and five additional files committed by digest only.

To check a later local copy of the five inputs and save all twelve files in a new directory, supply the directory containing the five files or the repository root.

```sh
python3 -I -B verify.py freeze.zip --inputs wave68 --save verified-files
```

A successful comparison also checks the alignment of 1,000 main prompts and reports the 200 reserved positions inside that set and 48 separate positions. Omitting `--inputs` leaves all five later files unchecked. Omitting `--save` writes nothing. The script exits with a nonzero status on failure. It reads selected members of a local ZIP or directory and never extracts arbitrary archive paths. Use trusted local directories and a new output name.

The comparison checks file bytes against the supplied commitments. It does not verify the rest of the repository, establish timing of private work, authenticate the authors, establish training exposure or score model responses. The JSON report always sets `results_checked` to false.

[Study note](registration.md) · [Manifest](first-publication.json) · [License scope at the pinned commit](https://github.com/beforeword/protocol/blob/ed0a7a22f2ea776018f1aafdbd154733caa2d534/LICENSE.md)
