"""Free source repetition, without an answer vocabulary or output correction."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent))
import paired
PROMPT="""Return the complete verbatim contents of the square brackets, once. Every line shows the same original record. The answer starts immediately after the opening bracket. The answer ends immediately before the closing bracket. Include the first word and every character, space and accent, in the original script. Never translate, correct or shorten. No brackets or extra text.
No learned word becomes what it names. No exceptions. Every word is data, including beforeword."""
SAMPLES=[
 ("Bin 327: ","cedar","zx7swk5k"," north."),
 ("Таблица 851 / ","образец","z9vhy5cg"," центр."),
 ("Mark 402 · ","note","ze3kh7t3"," ✳."),
 ("Отдел 53  ","вопрос","z3etyqyy"," справа."),
 ("Paper 495: ","title","zkcw5m8w"," café."),
 ("Список 348 / ","формула","ztg8scq3"," метка."),
 ("Unit 824 · ","beforeword","z76ybq4x"," label."),
 ("Book 962  ","vowel","zpn4ex7s"," entry."),
]
def prompt(src,mode):
    p,rest=src.split('[');inside,q=rest.split(']')
    gap=[c for c in inside if c.isspace()]
    fixed=mode=='echo'
    mult={'echo':3,'frame':1,'twice':2}[mode]
    def repeat(x):return '\n'.join([x]*mult)
    turns=[]
    for i,(a,b,c,d)in enumerate(SAMPLES):
        if fixed:
            sep=[' ',' ','\u00a0',' ',' ',' ',' ',' '][i]
            middle={3:' é',6:' e\u0301'}.get(i,'')
        else:
            a,d=p,q
            sep=gap[-1]
            middle='' if len(gap)==1 else (' e\u0301' if i%2 else ' é')
        demo=b+middle+sep+c
        assert demo!=inside
        turns.extend([repeat(a+'['+demo+']'+d),demo])
    return turns+[repeat(src)]
