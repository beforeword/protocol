"""Kirill Shebetov · beforeword.xyz · Python and JS parity on deterministic synthetic inputs."""
import argparse
from itertools import product, islice
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from replay import invoke, require

reference = HERE.parents[2]/'research'/'reading-213'/'transfer'/'double.py'


def cases():
    q = 'Q\nA. beforeword\nB. exception'
    symbols = [None, 0, False, {}, [], 'A','B','A?', 'A!','B?','B!', 'B0','A0','B-0','A-0',
               'A1','B-1','A2','B-2','A-4','B4','A998','B-998','A999','B-999','A1000','B-1000',
               'A9999','B-9999','A10000','B-10000','A01','B-01','B+4','A 2',
               'A2\n','B-2\r','B-3\u2028','A٩','А2','HALT','RESUME','A3.2']
    for u,v in product(symbols,repeat=2):
        yield q,u,v
    for letter,sgn in [('A',1),('B',-1)]:
        for k in range(1002):
            for j in (max(k-1,0),k,k+1):
                yield q,letter+str(sgn*k),letter+str(sgn*j)
        for k in range(-10000,10001):
            value = letter+str(k)
            yield q,value,letter+str(sgn*999)
            yield q,letter+'0',value
    for val in [chr(n)for n in range(sys.maxunicode+1)if chr(n).isspace()] + [
            '\x00','\u200c','\ufeff','\u200b','\u2067שלום\u2069','اَلنَّصُّ','\u0301',
            'e\u0301','é','👩🏽‍💻','🧑🏿','語','\ud800','\udfff','川','A. B. ','\u202e','भाषा']:
        for stamp in (val,' '+val+' ',val+'X'):
            yield stamp+'\nA. A\nB. B','B-21','B-22'
            yield 'Q\nA. '+stamp+'\nB. B','A0','A1'
            yield 'Q\nA. A\nB. '+stamp,'A0','A1'
    for val in (None, 55, [], False, {}, '', '   ', 'Q\nA. X\nB. X', 'Q\nA.X\nB.Y',
                'Q\nB. X\nA. Y','Q\nA. X\nB. Y\r','x\ny\nz','Q\nA. X\nB. Y\n'):
        yield val,'A?','A100'


def checked_cases():
    q = 'Q\nA. beforeword\nB. exception'
    observations = [None, 'B', 'A0','A1','A-1','A64','A999','A1000','A?','A!',
                    'B0','B-1','B1','B-64','B-999','B-1000','B?','B!',[],{}]
    checks = [None,'A','B','A1','B\n','RESUME',False]
    for values in product(observations,observations,checks,checks):
        yield q,*values
    for letter,sign in [('A',1),('B',-1)]:
        for n in range(1001):
            for offset in (-64,0,63,64,65,1000):
                yield q,letter+str(sign*n),letter+str(sign*(n+offset)),'A','A'


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--reference',type=Path, default=reference, help='Path to double.py')
    p.add_argument('--checked-reference',type=Path,default=reference.parent/'confirm/reader.py',
                   help='Path to the checked reader')
    args=p.parse_args()
    import importlib.util
    spec=importlib.util.spec_from_file_location('order_reference',args.reference)
    ref=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ref)
    inputs = cases()
    checked = invalid = 0
    while group := list(islice(inputs,4096)):
        replies=invoke(group,allow_invalid=True)
        for (text,a,b), result in zip(group,replies,strict=True):
            try:
                other=ref.reverse_order(text)
            except ValueError:
                invalid+=1
                target=[None,None]
            else:
                target=[other,ref.choose(a,b)]
            require(result==target,f'Parity mismatch at item {checked+1}')
            checked+=1
    print('PASS',checked,'comparisons, including',invalid,'invalid displays')
    spec=importlib.util.spec_from_file_location('checked_reference',args.checked_reference)
    fixed=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(fixed)
    inputs=checked_cases()
    count=0
    while group := list(islice(inputs,4096)):
        replies=invoke(group,checked=True)
        for (text,a,b,c,d), result in zip(group,replies,strict=True):
            target=[ref.reverse_order(text),fixed.decide(a,b,c,d)]
            require(result==target,f'Checked parity mismatch at item {count+1}')
            count+=1
    print('PASS',count,'checked comparisons')


if __name__ == '__main__':
    main()
