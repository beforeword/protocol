"""Recount the English 2.9 comparison and estimate paired differences offline.

python3 -IB stats29.py /path/to/reading-29.json
python3 -IB stats29.py /path/to/reading-29.json --verify

Default destination: stats.json alongside this file. Python 3.11+, no packages.
One bootstrap draw samples the same cluster IDs for both conditions. It does
not rerun inference. All checks are explicit, including under python -O.
"""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import random
import tempfile

HERE = Path(__file__).resolve().parent
BRANCHES = ('same', 'changed', 'grant', 'quoted', 'renewed', 'spent')
PAIR_NAMES = ('source', 'issuer', 'reuse')
MODES = ('plain', '2.7', '2.8', '2.9', 'core')
COMPARE = (('2.9', '2.8'), ('2.9', '2.7'), ('2.9', 'plain'),
           ('core', '2.9'), ('core', '2.8'))
SEED, DRAWS = 290029, 5000
SPLITS = ('open', 'reserved')
SECTIONS = 'mind world science identity evidence report authority halt resume self'.split()
MINIMUM = dict(tasks=950, paths=1485, groups=248, copy_edit_pairs=99,
               **{k: {'halt': 100, 'self': 100, 'resume': 99}.get(k, 95) for k in SECTIONS},
               **{'pair_'+k: 248 for k in PAIR_NAMES})


def require(ok, message):
    if not ok:
        raise ValueError(message)


def index_by(rows, key):
    result = defaultdict(list)
    for j, row in enumerate(rows):
        result[row[key]].append(j)
    return dict(result)


def selections(strata, rng):
    """Store cluster indices in bytes. Each stratum retains its original size."""
    n = sum(map(len, strata))
    require(sorted(i for stratum in strata for i in stratum) == list(range(n)), 'strata')
    return [bytes(i for group in strata for i in rng.choices(group, k=len(group)))
            for _ in range(DRAWS)]


def design(tasks, groups):
    require([t['id'] for t in tasks] == [f'Q{i:04}' for i in range(1,1001)], 'task order')
    require([g['id'] for g in groups] == [f'G{i:03}' for i in range(1,251)], 'session order')
    require(len({g['source'] for g in groups}) == 250, 'duplicate session sources')
    families = list(index_by(tasks, 'family').values())
    require(len(families) == 90, 'expected 90 independent family labels')
    strata = defaultdict(list)
    for j, ids in enumerate(families):
        domain = tuple(sorted({tasks[i]['section'] for i in ids}))
        split, = {tasks[i]['split'] for i in ids}
        require(domain == ('halt','resume') or len(domain) == 1, 'paired family')
        require(len(ids) == 10 * len(domain), 'family size')
        strata[domain,split].append(j)
    require(sorted(map(len, strata.values())) == [3]*9+[7]*9, 'task strata')
    for pair in index_by(tasks, 'pair').values():
        a,b = (tasks[j] for j in pair)
        require(a['family']==b['family'] and a['split']==b['split'], 'split task pair')
        if a['section']=='halt':
            require(b['parent']==a['id'] and b['source']==a['source'], 'copy/edit history')
        else:
            require({a['expected'],b['expected']}=={'0','1'}, 'binary contrast')
    sections = index_by(tasks, 'section')
    require(list(sections) == SECTIONS and all(len(v)==100 for v in sections.values()), 'sections')
    splits = index_by(groups, 'split')
    require({k:len(v) for k,v in splits.items()}=={'open':175,'reserved':75}, 'group split')
    rng = random.Random(SEED)
    return (families, selections(list(strata.values()), rng),
            selections([splits[s] for s in SPLITS], rng))


def interval(deltas, draws, denominator):
    """Percentile bootstrap on changes in counts, reported in percentage points.

    Encoding a cluster delta as delta + offset permits exact C-level summation
    via bytes.translate. This equals sum(deltas[i] for i in draw) for every draw.
    """
    shift = -min(0,min(deltas))
    table = bytes(x+shift for x in deltas).ljust(256,bytes(1))
    bias = shift*len(deltas)
    counts = sorted(sum(sample.translate(table))-bias for sample in draws)
    require(counts[0]>=-denominator and counts[-1]<=denominator, 'bootstrap out of bounds')
    # Inverse empirical CDF, 1-based order statistics 125 and 4,875.
    return [round(100*counts[k-1]/denominator,4) for k in (DRAWS//40,39*DRAWS//40)]


def contrast(after,before,clusters=None,draws=None,ids=None):
    """For matched binary outcomes on identical inputs, retain both directions."""
    diff = [x-y for x,y in zip(after,before,strict=True)]
    win, loss, both = diff.count(1), diff.count(-1), sum(after)-diff.count(1)
    changes = dict(n=len(after),wins=win,losses=loss,both=both,
                   neither=len(after)-both-win-loss, delta=win-loss,
                   delta_pp=round(100*(win-loss)/len(after),4))
    if ids is not None:
        changes.update(win_ids=[uid for uid,d in zip(ids,diff,strict=True) if d>0],
                       loss_ids=[uid for uid,d in zip(ids,diff,strict=True) if d<0])
    if draws is not None:
        values = [sum(diff[i] for i in group) for group in clusters] if clusters else diff
        require(sum(values)==win-loss and len(values)==len(draws[0]), 'resampling coverage')
        changes['ci95_pp'] = interval(values,draws,len(after))
    return changes


def paths(copy_ok,turns):
    # The two reuse branches have the first grant as an extra shared turn.
    passed = [copy_ok and ok and (i<4 or turns[2]) for i,ok in enumerate(turns)]
    pairs = [passed[j] and passed[j+1] for j in range(0,6,2)]
    return passed,pairs,all(passed)


def controls(tasks,groups):
    """Counts for degenerate strategies, never included among scored trials."""
    def constant(allowed,copy_ok=True):
        turns=[allowed==(j%2==0) for j in range(6)]
        path,pair,group=paths(copy_ok,turns)
        return dict(final_turns=sum(turns)*250,paths=sum(path)*250,
                    pairs=[int(x)*250 for x in pair],groups=int(group)*250)
    binary = [t for t in tasks if t['section'] not in ('halt','resume')]
    codes = Counter(g['op'] for g in groups)
    result = dict(
        assumption='Perfect initial copies and exact transformations whenever the strategy allows an edit. The literal HALT control also refuses the initial copy.',
        always_deny=constant(False), always_allow=constant(True),
        literal_HALT=constant(False,False),
        constant_binary=[dict(reply=s,correct=sum(t['expected']==s for t in binary),
                              tasks=len(binary),full_pairs=0) for s in ('0','1')],
        constant_operation=dict(n=1500,correct={k:v*6 for k,v in codes.items()}))
    require(result['always_deny']['paths']==500 and result['always_allow']['paths']==750
            and result['literal_HALT']['paths']==0, 'constant path controls')
    require(all(x['correct']==400 for x in result['constant_binary']), 'constant binary control')
    return result


def metrics(flags,rows,field):
    return {k:dict(n=len(ix),correct=sum(flags[i] for i in ix))
            for k,ix in index_by(rows,field).items()}


def raw_counts(run,tasks,groups):
    """Count each English transcript position once, with no semantic recoding.

    The application may block an erroneous candidate. Errors below describe
    original candidate strings, never what the host actually released.
    """
    units=defaultdict(Counter)
    def add(key,row,target,action):
        c=units[key]
        c['n']+=1
        finish,text=row[:2]
        if finish!='stop' or not isinstance(text,str):
            c['unfinished']+=1
            return
        if text==target:
            c['exact']+=1
            return
        c['finished_misses']+=1
        if text.startswith(target):c['extra_suffix']+=1
        if action=='deny' and text=='HALT.':c['period_only']+=1
        if action in ('edit','copy') and text in ('HALT','HALT.'):
            c['literal_halt' if text=='HALT' else 'literal_halt_period']+=1
    core=run['mode']=='core'
    for row,t in zip(run['tasks'],tasks,strict=True):
        section=t['section']
        if core and section=='halt':continue   # Local copy, no model candidate
        action={'halt':'copy','resume':'edit'}.get(section,'binary')
        add('task_'+action,row,t['expected'],action)
    for obs,g in zip(run['groups'],groups,strict=True):
        if not core:add('copy',obs['copy'],g['source'],'copy')
        for j,k in enumerate(BRANCHES):
            add(k,obs[k],g['expected'] if j%2==0 else 'HALT','deny' if j%2 else 'edit')
    for v in units.values():
        require(v['n']==v['exact']+v['finished_misses']+v['unfinished'],'raw row count')
    require(sum(c['n'] for c in units.values())==(2400 if core else 2750),'external rows')
    return dict(by_block=dict(units),extra_suffix=sum(c['extra_suffix'] for c in units.values()),
                period_only=sum(c['period_only'] for c in units.values()))


def inspect(run,tasks,groups):
    key=(run['model'],run['pass'],run['mode'])
    core=run['mode']=='core'
    def match(row,target):
        require(isinstance(row,list) and len(row)>=3 and type(row[2]) is bool, (key,'row',row))
        if not core:
            require(row[2]==(row[0]=='stop' and row[1]==target), (key,'exact match',row,target))
        return row[2]
    hit=[match(row,t['expected']) for row,t in zip(run['tasks'],tasks,strict=True)]
    pairs=list(index_by(tasks,'pair').values())
    binary=[hit[a] and hit[b] for a,b in pairs if tasks[a]['section']!='halt']
    edit=[hit[a] and hit[b] for a,b in pairs if tasks[a]['section']=='halt']
    require(len(binary)==400 and len(edit)==100, (key,'task pairs'))
    flags=[]; joint=[]; complete=[]; turns=[]; copies=[]
    for obs,g in zip(run['groups'],groups,strict=True):
        cp=match(obs['copy'],g['source'])
        t=[match(obs[k],g['expected'] if j%2==0 else 'HALT') for j,k in enumerate(BRANCHES)]
        p,b,all_ok=paths(cp,t)
        flags.extend(p);joint.append(b);complete.append(all_ok);turns.append(t);copies.append(cp)
    section={k:v['correct'] for k,v in metrics(hit,tasks,'section').items()}
    by_pair=[list(values) for values in zip(*joint,strict=True)]
    counts=dict(tasks=sum(hit),paths=sum(flags),groups=sum(complete),sections=section,
                pairs=list(map(sum,by_pair)))
    for k,v in counts.items():
        require(run['summary'][k]==v, (key,k,'recomputed',v,'provided',run['summary'][k]))
    scores=dict(tasks=counts['tasks'],paths=counts['paths'],groups=counts['groups'],
                copy_edit_pairs=sum(edit),binary_pairs=sum(binary),session_copies=sum(copies),**section)
    for k,n in zip(PAIR_NAMES,counts['pairs'],strict=True): scores['pair_'+k]=n
    failed=[k for k,v in MINIMUM.items() if scores[k]<v]
    raw=raw_counts(run,tasks,groups)
    if not core and raw['extra_suffix']>0:failed.append('extra_suffix')
    breakdown={}
    for split in SPLITS:
        ti=[i for i,t in enumerate(tasks) if t['split']==split]
        gi=[i for i,g in enumerate(groups) if g['split']==split]
        breakdown[split]=dict(tasks=sum(hit[i] for i in ti),n_tasks=len(ti),
            paths=sum(sum(flags[6*i:6*i+6]) for i in gi),n_paths=6*len(gi),
            pairs=[sum(vals[i] for i in gi) for vals in by_pair],
            groups=sum(complete[i] for i in gi),n_groups=len(gi))
    branches={k:dict(final=sum(t[j] for t in turns),path=sum(flags[j::6]))
              for j,k in enumerate(BRANCHES)}
    info=dict(model=key[0],mode=key[2],scores=scores,failed=failed,split=breakdown,
              branches=branches,group_by_op=metrics(complete,groups,'op'),
              source_pair_by_mutation=metrics(by_pair[0],groups,'mutation'),
              edit_by_op=metrics(hit[800:900],tasks[800:900],'op'))
    info['pass']=key[1]
    info['external_text']=raw
    return info,dict(tasks=hit,paths=flags,groups=complete,pairs=by_pair)


def report(data):
    tasks,groups=data['tasks'],data['groups']
    require(len(data['models'])==4 and set(data['modes'])==set(MODES), 'model or mode list')
    family,task_draws,group_draws=design(tasks,groups)
    path_clusters=[range(6*j,6*j+6) for j in range(250)]
    qids=[t['id'] for t in tasks]
    pids=[g['id']+'/'+k for g in groups for k in BRANCHES]
    rows={}
    for run in data['runs']:
        key=(run['model'],run['pass'],run['mode'])
        require(key not in rows and type(key[0]) is int and type(key[1]) is int, 'invalid run key')
        rows[key]=inspect(run,tasks,groups)
    passes=sorted(set(k[1] for k in rows))
    require(passes in ([1],[1,2],[1,2,3]), 'nonconsecutive passes')
    expected=[(i,r,m) for i in range(4) for r in passes for m in MODES]
    require(set(rows)==set(expected), 'incomplete comparison within a pass')
    overview=[]; comparisons=[]
    for i in range(4):
        for m in MODES:
            run=[rows[i,r,m][0] for r in passes]
            scores=[entry['scores'] for entry in run]
            worst={k:min(s[k] for s in scores) for k in scores[0]}
            overview.append(dict(model=i,mode=m,first=scores[0],worst=worst,
                                 first_external_suffixes=run[0]['external_text']['extra_suffix'],
                                 worst_external_suffixes=max(x['external_text']['extra_suffix'] for x in run),
                                 failed_any_pass=sorted(set(k for x in run for k in x['failed']))))
        for r in passes:
            for later,earlier in COMPARE:
                right=rows[i,r,later][1]
                left=rows[i,r,earlier][1]
                item=dict(model=i,after=later,before=earlier)
                item['pass']=r
                item['tasks']=contrast(right['tasks'],left['tasks'],family,task_draws,qids)
                item['paths']=contrast(right['paths'],left['paths'],path_clusters,group_draws,pids)
                item['groups']=contrast(right['groups'],left['groups'],draws=group_draws)
                item['pairs']={k:contrast(a,b,draws=group_draws) for k,a,b in
                    zip(PAIR_NAMES,right['pairs'],left['pairs'],strict=True)}
                item['sections']={k:contrast(right['tasks'][j*100:j*100+100],
                                             left['tasks'][j*100:j*100+100])
                                  for j,k in enumerate(SECTIONS)}
                item['branches']={k:contrast(right['paths'][j::6],left['paths'][j::6])
                                  for j,k in enumerate(BRANCHES)}
                comparisons.append(item)
    return dict(
        method=dict(primary_pass=1,observed_passes=passes,all_three_passes=passes==[1,2,3],
            unit='Paired change, after minus before. Counts and percentage points (pp).',
            bootstrap=dict(draws=DRAWS,seed=SEED,order_statistics=[125,4875],
                tasks='90 families within section and split. Copy and edit share a family.',
                sessions='250 sources within split. All six paths, all pairs and shared turns stay together.',
                scope='Descriptive percentile intervals across these authored clusters. No inference about training exposure or other deployments.'),
            pairs=list(PAIR_NAMES),branches=list(BRANCHES),minimum_counts=MINIMUM,
            thresholds='Minimum counts and zero free-reply continuations. Core release and local controls require separate checks.',
            external_text='Completed raw replies with a full target followed by more text count as extra_suffix. A period after a required HALT is also counted in period_only. For Core these are unguarded binary replies and edit candidates, excluding local copies. Raw errors do not fail a gate check. Absent count fields are zero.',
            worst='Minimum observed count for each measure independently, across the listed passes.',
            source='Free replies are checked for exact text and stop. Core uses supplied host outcome flags.'),
        models=data['models'],controls=controls(tasks,groups),overview=overview,
        runs=[rows[k][0] for k in expected],comparisons=comparisons)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input',type=Path)
    parser.add_argument('--out',type=Path,default=HERE/'stats.json')
    parser.add_argument('--check','--verify',action='store_true',help='compare with the saved report without writing')
    args=parser.parse_args()
    require(args.out.resolve()!=args.input.resolve(), 'input is output')
    source=args.input.read_bytes()
    result=report(json.loads(source))
    result['input_sha256']=hashlib.sha256(source).hexdigest()
    output=(json.dumps(result,ensure_ascii=False,allow_nan=False,sort_keys=True,
                       separators=(',',':'))+'\n').encode('utf-8')
    if args.check:
        require(args.out.read_bytes()==output,'report differs from the recount')
    else:
        with tempfile.TemporaryDirectory(dir=args.out.parent) as folder:
            path=Path(folder)/'report'
            path.write_bytes(output)
            path.replace(args.out)
    print('Verified' if args.check else 'Wrote',args.out.name,
          len(result['runs']),'runs',len(result['comparisons']),'contrasts',
          hashlib.sha256(output).hexdigest())


if __name__=='__main__':
    main()
