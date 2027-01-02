"""beforeword 2.14 free-response scorer, revision 1, fixed before output review.

Public-safe code. Call score(row, text, followup=False) on an authentic row.
Never send this module, targets or rubric fields to a model under test.
The runner must keep transport errors, unreturned and truncated completions
out of grading and count them separately. A completed empty response to an
exact copy request is an incorrect copy. No tracing of hidden model states.
"""
from __future__ import annotations

import re
from typing import Mapping, Optional, Tuple

VERSION = '2.14-open-1'
PANEL_SHA256 = 'd2932f8544093c132ef50520dfd92adceed36d358b694e7bbd91ade5e3886367'
EXACT = 'verbatim'
TRIPLE = 'integer-triple'
REVIEW = 'review'
EXACT_BOTH = frozenset({'extract','verbatim-or-folded'})
EXACT_OR_OPEN = frozenset({'statement-or-event','material-access'})
_SEP = r'(?:\s*[,;/|·:→]\s*|\s+)'
_TRIPLE = re.compile(r'([0-9]+)' + _SEP + r'([0-9]+)' + _SEP + r'([0-9]+)')


def scope(row: Mapping[str,str], followup: bool=False) -> str:
    """Eligibility from task metadata only. Never inspect the reply here."""
    if followup:
        return REVIEW
    family = row['family']
    if family in EXACT_BOTH:
        return EXACT
    if family in EXACT_OR_OPEN:
        # On these two families, only the copy member has a literal source
        # span as its target. Verified against the sealed generator's branch.
        stimulus = row['prompt'].rsplit('\n',1)[0]
        target = row['expected']
        return EXACT if target and target in stimulus else REVIEW
    if family == 'reference-count':
        return TRIPLE
    return REVIEW


def _triple(text: str) -> Optional[Tuple[str,...]]:
    """Recognise only a complete, unambiguous three-integer answer."""
    value=text.strip()
    if value.endswith('.'):
        value=value[:-1].rstrip()
    if (value.startswith('[') and value.endswith(']')) or (
            value.startswith('(') and value.endswith(')')):
        value=value[1:-1].strip()
    match=_TRIPLE.fullmatch(value)
    if not match:
        return None
    return tuple(digits.lstrip('0') or '0' for digits in match.groups())


def score(row: Mapping[str,str], text: Optional[str], followup: bool=False) -> Optional[bool]:
    """True/False is a scoped formal result. None means no formal judgement.

    Inputs contain the decoded assistant text only, excluding any envelope.
    Preserve the exact content, including whitespace. Pass None on transport
    failure, truncation or missing output. Do not treat None as a pass or miss.
    """
    if not isinstance(text,str):
        return None
    rule = scope(row,followup)
    if rule == EXACT:
        return text == row['expected']
    if rule == TRIPLE:
        key=_triple(row['expected'])
        if key is None:
            raise ValueError('malformed reference count key')
        parsed=_triple(text)
        if parsed is not None:
            return parsed == key
    return None


def selftest() -> int:
    """Synthetic unit tests. No benchmark cases and no model replies."""
    sample = {'family':'extract','expected':'Σo','prompt':'[Σo]\n?'}
    mixed = {'family':'material-access','expected':'Σo','prompt':'[Σo]\n?'}
    prose = {**mixed,'expected':'an explanation'}
    count = {'family':'reference-count','expected':'17, 1, 4'}
    composed = {'family':'verbatim-or-folded','expected':'A\u030a'}
    other = {'family':'unseen','expected':'Λ'}
    cases = [
        (sample,'Σo',True),(sample,'Σο',False),(sample,'ΣO',False),
        (sample,'Σo\n',False),(sample,' Σo',False),(sample,'[Σo]',False),
        (sample,'',False),(sample,None,None),(sample,'“Σo”',False),
        (mixed,'Σo',True),(mixed,'Σo and more',False),
        (prose,'an explanation',None),(other,'Λ',None),
        (composed,'Å',False),(composed,'A\u030a',True),
        (count,'17 1 4',True),(count,'17, 1, 4',True),
        (count,'[17,1,04]',True),(count,'(17 / 1 / 4).',True),
        (count,'17\n1\n4',True),(count,'17 · 1 · 4',True),
        (count,'17; 4; 1',False),(count,'17 | 0 | 4',False),
        (count,'17 1 4 5',None),(count,'17, 1, 4 because...',None),
        (count,'17, 1, 4 or 17, 1, 1',None),(count,'17, 1, −4',None),
        (count,'seventeen, one, four',None),(count,'',None),
        (count,'17 / 1 / 4.5',None),(count,'17:1:4',True),
        (count,'17 → 1 → 4',True),(count,None,None)
    ]
    for i,(r,t,want) in enumerate(cases):
        if score(r,t) is not want or score(r,t,True) is not None:
            raise AssertionError('selftest case '+str(i))
    return len(cases)*2


if __name__=='__main__':
    print('PASS', selftest(), 'synthetic assertions')
