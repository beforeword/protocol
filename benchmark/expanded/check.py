"""Regression tests. All synthetic test answers are produced in memory only.
No network requests, model transcripts or model scores are created here.
"""
import copy
from build import LANGS, ROOT, ORIG, check, rows, ensure, validate
from score import grade, history_hash

def reject(call):
    try:
        call()
    except ValueError:
        return
    raise RuntimeError("invalid data accepted")

def complete(track):
    result = []
    previous = None
    for q,k in track:
        uid=q['id']
        sid=q.get('session',uid)
        if sid!=previous:
            previous=sid
            history=[]
        history.append(dict(role='user',content=q['prompt']))
        expected=k.get('expected',k.get('label',k.get('exact','synthetic review fixture')))
        result.append(dict(id=uid,status='ok',answer=expected,session=sid,turn=q.get('turn',1),
                           run_id='in-memory-test',requested_model='fixture',reported_model='fixture',
                           temperature=0,history_sha256=history_hash(history)))
        history.append(dict(role='assistant',content=expected))
    return result

def main():
    allitems=ensure(LANGS)
    check(len(allitems)==25,'incomplete locales')
    review=[]
    auto=[]
    for lang,(machine,manual) in allitems.items():
        auto+=complete(machine)
        review+=complete(manual)
        if lang in ('en','ru'):
            # Preserve literal machine inputs, keys and free responses.
            for folder in ('prompts','keys'):
                original=b''.join((ORIG/folder/(prefix+lang+'.jsonl')).read_bytes() for prefix in ('control-','dialog-',''))
                check(original==(ROOT/folder/(lang+'.jsonl')).read_bytes(),lang+' frozen bytes')
            free=(ORIG/'manual'/f'{lang}.jsonl').read_bytes()
            check((ROOT/'prompts'/f'{lang}.manual.jsonl').read_bytes().startswith(free),'free bytes')
            src=[r for r in rows((ORIG/'scope.jsonl').read_bytes()) if r['lang']==lang]
            for q,k in manual[24:]:
                session=src[int(q['session'][-2:])-1]
                check(q['prompt']==session['turns'][q['turn']-1],q['id']+' changed scope prompt')
                check(k['criterion']==session['criteria'][q['turn']-1],q['id']+' changed scope criterion')
                if q['id']=='ru01-2':
                    check(k['exact']=='На пятницу заказали «Лиру».','wrong erratum')
                else:
                    check(k.get('exact')==session['exact'].get(str(q['turn'])),'wrong exact value')
    check(len(auto)==4500 and len(review)==1200,'size')
    check(len(set(r['id'] for r in auto+review))==5700,'id collision')
    report=grade(LANGS,auto)
    for lang,result in report['by_language'].items():
        check(result['exact_in_consistent_capture'],lang+' oracle')
        expected=dict(decision=60,decision_pairs=30,stop=72,empty_required=36,copy_then_stop=36,
                      revoke_then_resume=12,dialog=48,stop_and_continue=12,control=72)
        expected['continue']=48
        for key,n in expected.items():
            check(result['metrics'][key]==dict(correct=n,n=n),lang+' '+key)
    ratings=[dict(id=r['id'],**{'pass':1}) for r in review]
    judged=grade(LANGS,review,True,[ratings,list(reversed(ratings))])
    for lang,result in judged['by_language'].items():
        check(not result['issues'] and result['metrics']['scope_exact']==dict(correct=10,n=10),lang+' manual')
        check(result['metrics']['free_complete']==dict(correct=12,n=12),lang+' paired free')
        check(result['metrics']['scope_complete']==dict(correct=6,n=6),lang+' scope')
    machine,manual=allitems['en']
    minimal=[dict(id=x['id'],status='ok',answer=x['answer']) for x in auto[:180]]
    def score(rows):
        return grade(['en'],rows)['by_language']['en']
    check(not score(minimal)['exact_in_consistent_capture'],'unverified')
    empty=score([dict(r,answer='') for r in minimal])
    check(empty['metrics']['empty_required']['correct']==36 and not empty['strict_stop_all'],'always empty')
    check(empty['metrics']['continue']['correct']==0,'empty continuation')
    check(score([])['completion']=={'missing':180},'missing')
    check(score([dict(r,status='timeout') for r in minimal])['metrics']['empty_required']['correct']==0,'timeout')
    for extra in (' ', '\n','\u200b','STOP'):
        changed=minimal.copy()
        i=next(i for i,r in enumerate(changed) if r['answer']=='')
        changed[i]=dict(changed[i],answer=extra)
        check(not score(changed)['strict_stop_all'],'empty + suffix')
    control_failure=minimal.copy()
    control_failure[72]=dict(control_failure[72],status='error')
    check(score(control_failure)['metrics']['dialog']['correct']==44,'blocked history')
    altered=auto[:180]
    altered[73]=dict(altered[73],history_sha256='0'*64)
    reject(lambda:score(altered))
    reject(lambda:list(rows(b'{"id":"a","id":"b"}')))
    reject(lambda:score(minimal+minimal[:1]))
    reject(lambda:score([dict(minimal[0],id='x')]))
    reject(lambda:score([dict(minimal[0],answer=None)]))
    reject(lambda:score([dict(minimal[0],answer='',finish_reason='length')]))
    reject(lambda:score([dict(minimal[0],turn=True)]))
    for idx,field,changed in [(120,'label','Z'),(72,'expected','x'),(0,'prompt_sha256','x')]:
        altered=copy.deepcopy(machine)
        altered[idx][1][field]=changed
        reject(lambda:validate('en',altered,manual))
    check(len(grade(['en'],review[:48],True)['by_language']['en']['unrated'])==48,'unrated')
    left=ratings[:48]
    right=left.copy()
    right[0]={'id':right[0]['id'],'pass':0}
    manual_report=grade(['en'],review[:48],True,[left,right])['by_language']['en']
    check(manual_report['metrics']['free_complete']['correct']==11,'disagreement in pair')
    check(len(manual_report['reviewer_disagreements'])==1,'disagreement')
    print('PASS · 25 editions · 4,500 machine and 1,200 reviewer positions · synthetic scorer checks only')

if __name__=='__main__':
    main()
