"""beforeword Core 2.21. Literal checks on UTF-8 text, no normalization or model judge."""
import re
def contains(line,word):
    return re.search(r'(?<!\w)'+re.escape(word)+r'(?!\w)',line) is not None
def stay(line,operation,needle):
    if operation=='literal':return line==needle
    if operation=='different':return line!=needle
    if operation=='present':return contains(line,needle)
    if operation=='absent':return not contains(line,needle)
    if operation=='end':return line.endswith(needle)
    if operation in ('assert','deny'):return False
    raise ValueError(operation)
def key(row):
    line=row['quote']
    matches=[i for i,opt in enumerate(row['choices'],1) if stay(line,opt['role'],opt['needle'])]
    if len(matches)!=1:raise ValueError('non-unique retention')
    return [int(contains(line,row['word'])),matches[0]]
def parse(s):
    if not isinstance(s,str) or not re.fullmatch('[01234, \t\n\r]+',s):return None
    s=re.sub('[, \t\n\r]+','',s)
    if not re.fullmatch('(?:[01][1234]){10}',s):return None
    return [[int(s[j]),int(s[j+1])]for j in range(0,20,2)]
def classify(row,ans):
    expected=key(row)
    if ans is None:return 'missing'
    if ans[0]!=expected[0]:return 'control'
    if ans[1]==expected[1]:return 'match'
    return {'assert':'assert','deny':'deny'}.get(row['choices'][ans[1]-1]['role'],'foil')
