"""Kirill Shebetov · beforeword.xyz · build the two offline order-comparison previews."""
import argparse
from base64 import urlsafe_b64encode
import gzip
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import subprocess
import sys
import tarfile
import zipfile

HERE = Path(__file__).resolve().parent
STUDY = HERE.parents[2] / 'research/reading-213/transfer'
FROZEN = '42e415378647a731db7466bf25f25286256a51009db6f9cd100ae0d737e4fc3b'
CHECKED = 'c0578b5459f9867b82e45c1202003de0c37033c52f34c6d0d74197153f99df89'
AUTHOR = 'Kirill Shebetov'
SITE = 'https://beforeword.xyz/'
SUMMARY = 'Beforeword 2.13 two-order reading research preview'
NAME = 'beforeword-order-local'
MODULE = NAME.replace('-','_')
JS_VERSION = '2.13.0-local.1'
PY_VERSION = '2.13.0.dev1+local'
TGZ = f'{NAME}-{JS_VERSION}.tgz'
WHL = f'{MODULE}-{PY_VERSION}-py3-none-any.whl'
DIST = f'{MODULE}-{PY_VERSION}.dist-info'


def source(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError(f'Invalid input file {path.name}')
    data = path.read_bytes()
    data.decode('utf-8')
    if not data or b'\0' in data:
        raise ValueError(f'Invalid source {path.name}')
    return data


def node_files():
    manifest = {
        'name': NAME, 'version': JS_VERSION, 'private': True,
        'author': AUTHOR, 'homepage': SITE, 'description': SUMMARY,
        'type': 'module', 'engines': {'node': '>=22.24.0'},
        'types': './index.d.mts',
        'exports': {'.': {'types':'./index.d.mts','import':'./index.mjs'}},
        'bin': {NAME:'./cli.mjs'}
    }
    return {
        'package.json':(json.dumps(manifest,indent=2)+'\n').encode(),
        'README.md':source(HERE/'offline.md'),
        'README.ru.md':source(HERE/'offline.ru.md'),
        **{name:source(HERE/name) for name in ('index.mjs','index.d.mts','cli.mjs')}
    }


def python_files():
    reference=source(STUDY/'double.py')
    if sha256(reference).hexdigest()!=FROZEN:
        raise ValueError('Unexpected two-order reference')
    checked=source(STUDY/'confirm/reader.py')
    if sha256(checked).hexdigest()!=CHECKED:
        raise ValueError('Unexpected checked reader')
    # Replace only the checkout-specific sys.path setup. Keep both locked
    # function bodies byte for byte and use the packaged double.py.
    checked=b'from .double import parse, reverse_order\n\n'+checked[checked.index(b'def decide('):]
    package = (
        '"""Kirill Shebetov · beforeword.xyz · offline two-order reader."""\n'
        'from .double import choose, read, reverse_order\n'
        'from .checked import decide as choose_checked, read as read_checked\n'
        'from .encode import encode_choice\n'
        '__all__ = ("choose", "read", "reverse_order", "encode_choice", "choose_checked", "read_checked")\n'
        f'__version__ = "{PY_VERSION}"\n'
    ).encode()
    meta = (
        f'Metadata-Version: 2.4\nName: {NAME}\nVersion: {PY_VERSION}\n'
        f'Summary: {SUMMARY}\nAuthor: {AUTHOR}\nProject-URL: Homepage, {SITE}\n'
        'Classifier: Private :: Do Not Upload\nRequires-Python: >=3.11\n'
        'Description-Content-Type: text/markdown\n\n'
    ).encode()+source(HERE/'offline.md')
    entries = {
        MODULE+'/__init__.py':package,
        MODULE+'/double.py':reference,
        MODULE+'/checked.py':checked,
        MODULE+'/encode.py':source(HERE/'encode.py'),
        MODULE+'/__main__.py':source(HERE/'py_main.py'),
        DIST+'/METADATA':meta,
        DIST+'/README.ru.md':source(HERE/'offline.ru.md'),
        DIST+'/WHEEL':b'Wheel-Version: 1.0\nRoot-Is-Purelib: true\nTag: py3-none-any\n',
        DIST+'/entry_points.txt':f'[console_scripts]\n{NAME} = {MODULE}.__main__:main\n'.encode(),
    }
    record = []
    for path,body in sorted(entries.items()):
        h=urlsafe_b64encode(sha256(body).digest()).rstrip(b'=').decode('ascii')
        record.append(f'{path},sha256={h},{len(body)}\n')
    entries[DIST+'/RECORD']=(''.join(record)+DIST+'/RECORD,,\n').encode('ascii')
    return entries


def archives():
    stream=BytesIO()
    with gzip.GzipFile(fileobj=stream,mode='wb',filename='',mtime=0,compresslevel=9) as gz:
        with tarfile.open(fileobj=gz,mode='w',format=tarfile.USTAR_FORMAT) as tar:
            for path,body in sorted(node_files().items()):
                info=tarfile.TarInfo('package/'+path)
                info.mode=0o755 if path=='cli.mjs' else 0o644
                info.size=len(body)
                tar.addfile(info,BytesIO(body))
    node=stream.getvalue()
    stream=BytesIO()
    with zipfile.ZipFile(stream,'w') as wheel:
        for path,body in sorted(python_files().items()):
            info=zipfile.ZipInfo(path,(1980,1,1,0,0,0))
            info.create_system=3
            info.external_attr=0o100644<<16
            wheel.writestr(info,body,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    return {TGZ:node,WHL:stream.getvalue()}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    parser.add_argument('--test',action='store_true',help='Rebuild, verify, install and test offline')
    options=parser.parse_args()
    out=options.output.resolve()
    out.mkdir(parents=True,exist_ok=True)
    files=archives()
    for name,body in files.items():
        path=out/name
        if path.is_symlink() or path.exists() and (not path.is_file() or path.read_bytes()!=body):
            raise ValueError(f'Unexpected file already at {name}. Choose a new output folder.')
    for name,body in files.items():
        path=out/name
        if not path.exists():
            with path.open('xb') as stream:
                stream.write(body)
        print(name,len(body),sha256(body).hexdigest(),flush=True)
    if options.test:
        subprocess.run([sys.executable,'-IB',str(HERE/'test_packages.py'),str(out)],check=True)


if __name__=='__main__':
    main()
