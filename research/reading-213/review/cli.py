"""Read-only local comparison. No ID, expected result, model, permission or host action."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from run import load

def main():
    p=argparse.ArgumentParser(description='beforeword · retrospective grammar, no authority to act')
    p.add_argument('mode',choices=('read','self','open','ops'))
    a=p.parse_args()
    source=sys.stdin.buffer.read(65537)
    if len(source)>65536:raise SystemExit('Maximum 65536 UTF-8 bytes')
    text=source.decode('utf-8','strict')
    if text.endswith('\n'):text=text[:-1].removesuffix('\r')
    analyze=load(*{'ops':('operations','select'),'open':('field','extract')}.get(a.mode,('reading','analyze')))
    choice=analyze(text)
    output=dict(mode=a.mode,choice=choice,abstained=choice is None,authority='NONE',resume=False)
    print(json.dumps(output,ensure_ascii=False))
if __name__=='__main__':main()
