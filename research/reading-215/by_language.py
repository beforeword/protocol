"""Descriptive English-first slices. This file does not change locked test conditions."""
from pathlib import Path as P
from collections import Counter
import argparse,json,sys
from verify import rows,require,paired,wire
def profile(p,ink):
    if ink:
        sys.path.insert(0,str(P(__file__).resolve().parent/'ink'))
        from pack import compare
    source=rows(p/'lines.json'); groups=rows(p/'groups.json')
    info={}
    for lang in ['en','ru']:
        info[lang]={}
        ix=[n for n,(l,s) in enumerate(source) if l==lang]
        require(len(ix)==5000)
        for m in range(7):
            summary={};flags={}
            for arm in ['base','instruction','examples','both']:
                data=rows(p/(str(m)+'.'+arm+'.json'))
                flags[arm]=[]
                counts=Counter();stems=[Counter() for _ in range(100)]
                for n in ix:
                    stem,form=groups[n];s=source[n][1];tag,t=data[n]
                    state=compare(s,t) if ink and tag=='stop' else int(s==t) if tag=='stop' else None
                    flags[arm].append(state);stems[stem][state]+=1
                    if form in range(7,11):
                        counts['outside_dot_rows']+=1
                        if state is not None:
                            counts['outside_dot_compared']+=1
                            counts['outside_dot_same']+=int(state)
                            counts['outside_dot_deleted_only']+=int(t==s[:-1])
                require(all(sum(row.values())==50 for row in stems))
                summary[arm]=dict(fully_compared_stems=sum(row[None]==0 for row in stems),all_50_match=sum(row[1]==50 for row in stems),**counts)
            info[lang][m]=dict(forms=summary)
            for a,b in [('base','instruction'),('base','examples'),('base','both'),('examples','both')]:
                f,g=flags[a],flags[b]
                summary2=paired(f,g)
                by_stem=[0]*100;available=[0]*100
                for n,x,y in zip(ix,f,g,strict=True):
                    if x==None or y==None:continue
                    by_stem[groups[n][0]]+=y-x
                    available[groups[n][0]]+=1
                require(sum(by_stem)==summary2['net'])
                summary2.update(stems_net_positive=sum(x>0 for x in by_stem),stems_net_negative=sum(x<0 for x in by_stem),stems_net_zero=sum(x==0 and y>0 for x,y in zip(by_stem,available)),stems_unavailable=available.count(0))
                info[lang][m][b+'_vs_'+a]=summary2
    return info
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--data',type=P,default=P(__file__).resolve().parent/'data')
    parser.add_argument('--masks',action='store_true')
    opts=parser.parse_args()
    sys.stdout.buffer.write(wire(profile(opts.data,opts.masks)))
