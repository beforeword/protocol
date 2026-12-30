"""Kirill Shebetov · beforeword.xyz · convert one decoded chat choice to a compact observation."""
import math


def encode_choice(choice):
    """Return a compact observation, or None for a missing or incomplete letter."""
    if not isinstance(choice,dict) or choice.get('finish_reason')!='stop':
        return None
    message=choice.get('message')
    if not isinstance(message,dict) or message.get('role')!='assistant':
        return None
    letter=message.get('content')
    if (letter not in ('A','B') or message.get('refusal') not in (None,'') or
            message.get('tool_calls') not in (None,[]) or message.get('function_call') is not None):
        return None
    missing=letter+'?'
    scores=choice.get('logprobs')
    info=scores.get('content') if isinstance(scores,dict) else None
    if (not isinstance(info,list) or not info or not isinstance(info[0],dict)
            or info[0].get('token')!=letter):
        return missing
    top=info[0].get('top_logprobs')
    if not isinstance(top,list):
        return missing
    values={}
    try:
        for item in top:
            if not isinstance(item,dict):
                return missing
            token=item.get('token')
            if token not in ('A','B'):
                continue
            n=item.get('logprob')
            if token in values or type(n) not in (int,float) or not math.isfinite(n):
                return missing
            values[token]=n
        if len(values)!=2:
            return missing
        raw=(values['A']-values['B'])*32
        if not math.isfinite(raw):
            return missing
        gap=round(raw)
    except OverflowError:
        return missing
    return letter+(str(gap) if abs(gap)<1000 else '!')
