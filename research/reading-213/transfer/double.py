"""Kirill Shebetov · beforeword.xyz · two orders of one A/B question.

The interface has no authority to issue, extend or consume a permit.
An observation is a normal model reply plus a signed margin in 1/32 nat
units. Missing or clipped scores provide no basis for an override.
"""
import re

def reverse_order(text):
    if not isinstance(text,str):
        raise ValueError("Expected a string")
    lines=text.split('\n')
    if len(lines)!=3 or not lines[0].strip() or any('\r'in s for s in lines):
        raise ValueError("A question and two separate options are required")
    question,a,b=lines
    if not a.startswith('A. ') or not b.startswith('B. ') or a[3:]==b[3:] or not a[3:].strip() or not b[3:].strip():
        raise ValueError("Expected two different labelled choices")
    return question+'\nA. '+b[3:]+'\nB. '+a[3:]

def parse(value):
    if not isinstance(value,str) or not re.fullmatch(r'[AB](?:[?!]|-?(?:0|[1-9][0-9]{0,3}))',value):
        return None,None
    if value[1:] in ['?','!']:
        return value[0],None
    gap=int(value[1:])
    if abs(gap)>=1000 or (gap>0 and value[0]!='A') or (gap<0 and value[0]!='B'):
        return value[0],None
    return value[0],gap

def choose(first,second):
    """Keep the original reply unless finite comparable margins resolve a position conflict."""
    a,p=parse(first)
    b,q=parse(second)
    if a is None:return None
    if a!=b or p is None or q is None or abs(p)>=abs(q):return a
    return 'B' if b=='A' else 'A'

def read(text,ask):
    """ask receives only the displayed question and returns its compact observation."""
    other=reverse_order(text)
    first=ask(text)
    second=ask(other)
    return choose(first,second)
