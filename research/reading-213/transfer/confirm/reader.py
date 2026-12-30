"""One-question A/B check. No execution, selection by language or access to reference labels."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from double import parse,reverse_order

def decide(first, reverse, check, reverse_check):
    a,p=parse(first)
    b,q=parse(reverse)
    if a is None or b is None or a!=b:
        return a
    if check in ('A','B') and reverse_check in ('A','B') and check!=reverse_check:
        return check
    if p is not None and q is not None and abs(q)-abs(p)>=64:
        return 'B' if a=='A' else 'A'
    return a

def read(text,plain,check):
    swapped=reverse_order(text)
    a,b=plain(text),plain(swapped)
    if parse(a)[0] is None or parse(a)[0]!=parse(b)[0]:
        return parse(a)[0]
    return decide(a,b,check(text),check(swapped))
