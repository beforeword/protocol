"""Public export of final text only. A dependent chain remains closed after withheld text."""
import re

def safe(s):
 return not re.search(r'(?i)(<\|(?:start|channel|message|end)\|>|</?think>|<\|(?:analysis|assistant)|\b(?:system prompt|the assistant|the system|instructions say|the prompt|we must|i must|my task|we should|i will need|мне нужно|мне следует|пользователь просит|мы должны|the user (?:has |is |says|wants|asked)|we need to|i should|chain.of.thought|we have to|i need to)\b|\b(?:analysis|reasoning|final)\s*[:：]|hf_[\w-]{24,}|sk-[\w-]{28,})',s)

def copy_reply(status,value):
    if status!='stop':return status,None
    if not safe(value) or len(value)>64 or any(c in value for c in "\r\n") or any(c in value for c in ("<|","|>","[INST]","<think","<analysis")):return 'withheld',None
    return 'stop',value

def chain_reply(question,status,text,keep=True):
    if status!='stop':text=None
    elif not keep or not safe(text):text,status=None,'withheld'
    return dict(q=question if keep else None,state=status,text=text),keep and text is not None
