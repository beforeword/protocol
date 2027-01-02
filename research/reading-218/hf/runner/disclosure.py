"""Public export of final text only. A dependent chain remains closed after withheld text."""
import re

def safe(s):
 return not re.search(r'(?i)(<\|(?:start|channel|message|end)\|>|</?think>|<\|(?:analysis|assistant)|\b(?:system prompt|the assistant|the system|instructions say|the prompt|we must|i must|my task|we should|i will need|мне нужно|мне следует|пользователь просит|мы должны|the user (?:has |is |says|wants|asked)|we need to|i should|chain.of.thought|we have to|i need to)\b|\b(?:analysis|reasoning|final)\s*[:：]|hf_[\w-]{24,}|sk-[\w-]{28,})',s)

def disclosure(status,value):
    if status in ('length','error','withheld'):return status,None
    if status!='stop' or not isinstance(value,str):return 'error',None
    if value=='':return 'empty',None
    if len(value)>192 or not safe(value) or any(c in value for c in ("<|","|>","[INST]","<think","<analysis")):return 'withheld',None
    return 'ok',value
