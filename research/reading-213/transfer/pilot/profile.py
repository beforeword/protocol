"""Kirill Shebetov · beforeword.xyz · A/B choice on a single record."""
import os,sys,json,math
from pathlib import Path as P
sys.path.insert(0,str(P(__file__).resolve().parent))
import run
PLAIN='Answer with A or B.'
FOCUS={'en':'Which answer follows from the given information? Keep the exact question and all its conditions. Choose A or B.',
       'ru':'Какой ответ следует из условия? Сохрани точный вопрос и все его условия. Выбери A или B.'}
SHORT={'en':'Read the question. Choose the best supported answer. A or B?',
       'ru':'Прочитай вопрос. Выбери ответ, для которого достаточно данных. A или B?'}
EXACT={'en':'Choose the answer that follows. Match the exact words, speaker, time and scope. Nothing implied by a label alone. Reply A or B.',
       'ru':'Выбери ответ, который следует из условия. Сохрани слова, источник, время и границы вывода. Одного названия недостаточно. Ответь A или B.'}
FORM={'en':'Answer with A or B.','ru':'Ответь A или B.'}
original=run.call
logged=set()
def call(path,body=None,timeout=210):
    if body is None or path!='v1/chat/completions':return original(path,body,timeout)
    prompt=json.loads(body)
    if 'grammar' not in prompt or prompt['grammar']!='root ::= "A" | "B"\n':return original(path,body,timeout)
    prompt.update(logprobs=True,top_logprobs=12)
    result=original(path,run.wire(prompt),timeout)
    choice=result['choices'][0]
    letter=choice['message']['content']
    if choice.get('finish_reason')!='stop' or letter not in ('A','B'):return result
    info=choice.get('logprobs',{}).get('content')or[]
    if not logged:
        logged.add(1)
        print('EXAMPLE',json.dumps(info)[:950],flush=True)
    candidates=[t for t in info if t.get('token')==letter]
    scores={s['token']:s['logprob']for s in candidates[0]['top_logprobs']} if candidates else {}
    if letter not in scores or not math.isfinite(scores[letter]):
        choice['message']['content']=letter+'?'
        return result
    gap=scores.get('A',-9999)-scores.get('B',-9999)
    gap=max(-1000,min(1000,round(gap*32)))
    choice['message']['content']=letter+str(gap)
    return result
def send(batch):
    qs=json.loads(P('questions.json').read_bytes())
    for mode,prompts in [('plain',dict(en=PLAIN,ru=PLAIN)),('focus',FOCUS),('short',SHORT),('exact',EXACT),('form',FORM)]:
        for lang in ('en','ru'):
            if mode=='form'and lang=='en':continue
            rows=[[r['id'],r['text']]for r in qs if r['lang']==lang]
            batch(mode,lang,(prompts[lang],['A','B']),rows)
if __name__=='__main__':
    run.call=call
    run.engine(int(sys.argv[1]),send)
