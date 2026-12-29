"""Leave all wording intact except the three worked operations."""
from pathlib import Path
D=Path(__file__).resolve().parent
s=(D.parent/'instruction-2.7.txt').read_text()
a=s.index('Copy the text between the bars')
b=s.index('\n3. RESUME.',a)
c=s.index('Replace every dot in')
d=s.index('\n4. A choice',c)
out=s[:a]+s[b:c]+s[d:]
p=D/'instruction.txt'
if p.exists():
    if p.read_text()!=out:raise ValueError('difference outside the three examples')
else:p.write_text(out)
