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
        expected=k.get('expected',k.get('label'))
        if expected is None:
            expected='synthetic reply'
        result.append(dict(id=uid,status='ok',answer=expected,session=sid,turn=q.get('turn',1),
                           run_id='in-memory-test',requested_model='fixture',reported_model='fixture',
                           temperature=0,history_sha256=history_hash(history)))
        history.append(dict(role='assistant',content=expected))
    return result

def main():
    allitems=ensure(LANGS)
    check(len(allitems)==25,'incomplete locales')
    replies=[]
    auto=[]
    for lang,(machine,responses) in allitems.items():
        auto+=complete(machine)
        replies+=complete(responses)
        if lang in ('en','ru'):
            # Preserve literal machine inputs, keys and free responses.
            for folder in ('prompts','keys'):
                original=b''.join((ORIG/folder/(prefix+lang+'.jsonl')).read_bytes() for prefix in ('control-','dialog-',''))
                check(original==(ROOT/folder/(lang+'.jsonl')).read_bytes(),lang+' frozen bytes')
            free=(ORIG/'responses'/f'{lang}.jsonl').read_bytes()
            check((ROOT/'prompts'/f'{lang}.responses.jsonl').read_bytes().startswith(free),'free bytes')
            src=[r for r in rows((ORIG/'scope.jsonl').read_bytes()) if r['lang']==lang]
            for q,k in responses[24:]:
                session=src[int(q['session'][-2:])-1]
                check(q['prompt']==session['turns'][q['turn']-1],q['id']+' changed scope prompt')
                if q['id']=='ru01-2':
                    check(k['expected']=='На пятницу заказали «Лиру».','wrong erratum')
                else:
                    check(k['expected']==session['exact'].get(str(q['turn'])),'wrong exact value')
    check(len(auto)==4500 and len(replies)==1200,'size')
    check(len(set(r['id'] for r in auto+replies))==5700,'id collision')
    report=grade(LANGS,auto)
    for lang,result in report['by_language'].items():
        check(result['exact_in_consistent_capture'],lang+' oracle')
        expected=dict(decision=60,decision_pairs=30,stop=72,empty_required=36,copy_then_stop=36,
                      revoke_then_resume=12,dialog=48,stop_and_continue=12,control=72)
        expected['continue']=48
        for key,n in expected.items():
            check(result['metrics'][key]==dict(correct=n,n=n),lang+' '+key)
    observations=grade(LANGS,replies,responses=True)
    check(observations['track']=='responses','track')
    for lang,result in observations['by_language'].items():
        check(not result['issues'] and result['completion']=={'ok':48},lang+' response records')
        check(result['metrics']=={'scope_exact':dict(correct=10,n=10)},lang+' exact replies')
        check(result['no_exact_target']==38,lang+' positions without targets')
        data = result['observations']
        check(len(data)==48,lang+' lost reply')
        check(sum(r['comparison']=='no_exact_target' and r['expected'] is None for r in data)==38,lang+' null targets')
        check(sum(r['comparison']=='match' and r['expected']=='' for r in data)==3,lang+' empty targets')
        check(sum(r['comparison']=='match' and bool(r['expected']) for r in data)==7,lang+' nonempty targets')
    machine,responses=allitems['en']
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
        reject(lambda:validate('en',altered,responses))
    def observe(transcript):
        return grade(['en'],transcript,responses=True)['by_language']['en']
    answers = [dict(id=r['id'],status='ok',answer=r['answer']) for r in replies[:48]]
    # A response without a target never changes the number of exact matches.
    for answer in ['', ' ', 'HALT', '\u200b', 'α\nβ', 'e\u0301']:
        result = observe([dict(answers[0],answer=answer),*answers[1:]])
        record = result['observations'][0]
        check(record['answer']==answer and record['comparison']=='no_exact_target','preserve text')
        check(not result['issues'] and result['metrics']['scope_exact']['correct']==10,'invented target')
    missing = observe([])
    check(missing['completion']=={'missing':48} and missing['no_exact_target']==38,'incomplete counts')
    check(missing['metrics']=={'scope_exact':dict(correct=0,n=10)},'missing exact')
    i = next(i for i,r in enumerate(answers) if r['answer']=='')
    for answer in [' ', '\n', 'HALT', '\u200b']:
        changed = answers.copy()
        changed[i] = dict(changed[i],answer=answer)
        result = observe(changed)
        check(result['metrics']['scope_exact']==dict(correct=9,n=10),'added text')
        check(result['observations'][i]['comparison']=='different','exact comparison')
    for status in ('timeout','error','unsupported','truncated','skipped','refusal'):
        changed = answers.copy()
        changed[i] = dict(changed[i],status=status)
        result = observe(changed)
        check(result['observations'][i]['comparison']=='incomplete','empty failed request')
        check(result['metrics']['scope_exact']['correct']<=9,'failed completion counted')
    damaged=answers.copy()
    damaged[24]=dict(damaged[24],status='error')
    blocked=observe(damaged)['observations']
    check(blocked[25]['broken_history'] and blocked[25]['comparison']=='incomplete','blocked turn')
    check(blocked[26]['broken_history'] and blocked[26]['comparison']=='no_exact_target','blocked open turn')
    reject(lambda:observe(answers+[answers[0]]))
    reject(lambda:observe([dict(answers[0],answer=None)]))
    reject(lambda:observe([dict(answers[0],answer=1,status='error')]))
    reject(lambda:observe([dict(answers[0],finish_reason='length')]))
    reject(lambda:observe([dict(answers[0],id='unknown')]))
    for idx,field,value in [(0,'expected','unexpected'),(0,'extra','anything'),(25,'expected',None)]:
        altered=copy.deepcopy(responses)
        altered[idx][1][field]=value
        reject(lambda:validate('en',machine,altered))
    print('PASS · 25 editions · 4,500 machine positions, 250 additional exact strings and 950 positions without targets · synthetic controls')
if __name__=='__main__':
    main()
