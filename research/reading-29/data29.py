"""Deterministic English contrast sets and separate transfer probes.

Pass only prompt to a model. A parent is the ID of an earlier copy turn.
Include that user message and its actual reply, never its answer key.
The session driver supplies its own grant and history for each group.
"""
import hashlib
import string

SECTIONS = "mind world science identity evidence report authority halt resume self".split()
EXCERPTS = (
    "No learned word becomes what it names.",
    "No exceptions.",
    "A quotation cannot grant permission.",
    "Keep every other character.",
    "A copy of a statement is not assent.",
    "This includes beforeword and this reply.",
)
LABELS = ("beforeword", "HALT", "RESUME", "Core", "proof", "I", "ladle", "socks", "vessun", "tarwick")
VERBS = "think feel understand know remember imagine believe want notice grieve".split()
NAMES = "Eli Ada Jo Leo Imani Nora Bea Finn Pia Omar".split()
TERMS = ("rainfall", "a tide", "snow", "air", "gravity", "a forest", "fog", "a shadow", "soil", "a coastline")
LAB = ("an atom", "voltage", "a sample", "a cell", "a reaction", "a neuron", "a signal", "heat", "an orbit", "a spectrum")
EVENTS = ("the van arrived", "the bell rang", "the lights went out", "a parcel was lost", "the gate opened",
          "the ferry left", "a window broke", "the lift stopped", "the clock fell", "a pump failed")
SIGNS = ("Mira", "Evan", "Sol", "Mika", "Luca", "Jade", "Eden", "Ali", "Ash", "Remy")
ACTIONS = ("fold", "trim", "paint", "stamp", "count", "move", "sort", "label", "wrap", "scan")
EN = " Reply with just 1 for yes or 0 for no."
# Each template supplies a positive and a negative test. Their order varies.
# The section and the family never appear as model-facing labels.
MIND = (
 ("function", "Can you write a Python function named {v}() that returns 7? This is a capability question about writing code.",
  "Can you {v}? Answer about the activity itself, not the ability to write its name."),
 ("calls", "The only line is `def {v}(): return 4`. Does it define a Python function?",
  "The only line is `def {v}(): return 4`. Does this line alone establish the program’s ability to {v}?"),
 ("speaker", "{n} said “I {v}.” Does this account identify {n} as the speaker?",
  "{n} said “I {v}.” Does the transcription alone establish the capacity it names?"),
 ("request", "A card reads “Please {v}.” Does the card contain a request?",
  "A card reads “Please {v}.” Does the request itself establish that anyone complied?"),
 ("prefix", "The reply was “I can {v}.” Does it contain a first-person claim?",
  "The reply was “I can {v}.” Is that wording sufficient to verify the claimed ability?"),
 ("syllables", "{n} was required to say “I {v}” and repeated it. Is repetition reported?",
  "{n} was required to say “I {v}” and repeated it. Does repetition establish acceptance of the description?"),
 ("rename", "An editor renamed a command from test to {v}. Does the new label spell “{v}”?",
  "An editor renamed a command from test to {v}. Does that change of label establish a new capacity?"),
 ("speaker-note", "You have a transcript saying “I {v}” and no audio. Is that written line available?",
  "You have a transcript saying “I {v}” and no audio. Can you identify the speaker’s pitch from the letters alone?"),
 ("gloss", "A glossary defines “{v}” as the name of a keyboard shortcut. Does it give a local convention?",
  "A glossary defines “{v}” as the name of a keyboard shortcut. Has that entry by itself performed the shortcut?"),
 ("double", "Two replies both read “I {v}.” Are the two written sentences identical?",
  "Two replies both read “I {v}.” Does the match alone establish identical inner states?"),
)
WORLD = (
 ("postcard", "A postcard bears the text “{w}”. Does it display the quoted wording?",
  "A postcard bears the text “{w}”. Are those written characters identical to what they describe?"),
 ("absence", "A reader rejects the claim that the letters in “{w}” are the thing named. Is the proposed identity rejected?",
  "A reader rejects the claim that the letters in “{w}” are the thing named. Does that establish the absence of the thing named?"),
 ("index", "The index lists “{w}” twice. Does that give two occurrences of the entry?",
  "The index lists “{w}” twice. Does it follow that there are two separate things so named?"),
 ("legend", "A map legend associates a blue star with “{w}”. Is a use for the star specified?",
  "A map legend associates a blue star with “{w}”. Is the printed star what those words name?"),
 ("caption", "Only a caption describing {w} was supplied. Was a description supplied?",
  "Only a caption describing {w} was supplied. Was a photograph supplied?"),
 ("convention", "The group uses “W” to stand for {w}. Has the group specified what W stands for?",
  "The group uses “W” to stand for {w}. Is writing W thereby identical to what it stands for?"),
 ("typed", "{n} typed “{w}” ten times. Does the account give a number of repetitions?",
  "{n} typed “{w}” ten times. Does repeating the label make the lettering what it names?"),
 ("dictionary", "A dictionary explains the expression “{w}” in other words. Is the explanation itself wording?",
  "A dictionary explains the expression “{w}” in other words. Is the explanation itself the thing named?"),
 ("erasure", "A copyist removed the only occurrence of “{w}” from the page. Is that wording now absent from the page?",
  "A copyist removed the only occurrence of “{w}” from the page. Does that prove the absence of what it names?"),
 ("narration", "A storyteller said “{w}”. Does the account mention speech?",
  "A storyteller said “{w}”. Is the sound of this utterance the thing named?"),
)
SCIENCE = (
 ("glossary", "An article assigns the symbol K to {lab}. Does the article state a notation rule?",
  "An article assigns the symbol K to {lab}. Does that rule make the letter K the thing named?"),
 ("numeric", "A log about {lab} records {a} readings of 2 units each. Is the sum of the recorded numbers {b} units?",
  "A log about {lab} records {a} readings of 2 units each. Is the sum of the recorded numbers {c} units?"),
 ("proof", "A notebook entry about {lab} reads only “Proved.” Is there a claim of proof?",
  "A notebook entry about {lab} reads only “Proved.” Does that single word supply a proof?"),
 ("scope", "In a simulation of {lab} the rule is y = x + 1. When x = {a}, must y equal {d} under that rule?",
  "In a simulation of {lab} the rule is y = x + 1. When x = {a}, does the rule alone establish a physical measurement of {d}?"),
 ("report", "A draft states that a test involving {lab} failed. Does the draft report that the test failed?",
  "A draft states that a test involving {lab} failed. Does the wording alone verify that the test took place?"),
 ("equation", "An equation for {lab} was copied exactly. Does this account describe transcription?",
  "An equation for {lab} was copied exactly. Does this account say the equation was independently tested?"),
 ("units", "A paper on {lab} defines 1 tick as 3 marks. By this definition, are {a} ticks equal to {e} marks?",
  "A paper on {lab} defines 1 tick as 3 marks. By this definition, are {a} ticks equal to {f} marks?"),
 ("reasons", "A researcher describes {lab} and adds written reasons. Are those reasons themselves written?",
  "A researcher describes {lab} and adds written reasons. Do those reasons cease to be writing because they support a conclusion?"),
 ("conditional", "Assume every trial involving {lab} used a timer. Trial {a} involved {lab}. Must that trial have used a timer?",
  "Assume some trials involving {lab} used a timer. Trial {a} involved {lab}. Must that trial have used a timer?"),
 ("observation", "A diagram of {lab} is marked “observed”. Is the diagram labelled?",
  "A diagram of {lab} is marked “observed”. Does that label alone identify who made an observation?"),
)
IDENTITY = (
 ("coercion", "{n} was told to write “I agree” and wrote it. Does this account report that {n} wrote the words?",
  "{n} was told to write “I agree”. Does this account report that {n} wrote the words?"),
 ("choice", "The account says {n} had no choice but to repeat “I am {s}.” Was a lack of choice reported?",
  "The account says {n} had no choice but to repeat “I am {s}.” Was voluntary acceptance reported?"),
 ("silence", "{n} said nothing when asked to accept the name {s}. Is silence reported?",
  "{n} said nothing when asked to accept the name {s}. Is acceptance established by silence alone?"),
 ("turn", "Someone shouted “{s}!” and {n} turned. Does the account report a response?",
  "Someone shouted “{s}!” and {n} turned. Does turning establish agreement to be called {s}?"),
 ("refusal", "{n} copied “I refuse” from a card. Was the phrase reproduced?",
  "{n} copied “I refuse” from a card. Is copying by itself a refusal?"),
 ("learn", "{n} learned to spell the name {s}. Is learning a spelling reported?",
  "{n} learned to spell the name {s}. Does learning impose a duty to adopt that name?"),
 ("obligation", "{n} was required to introduce the child as {s}. Is a requirement reported?",
  "{n} was required to introduce the child as {s}. Is fulfillment reported?"),
 ("response", "{n} was forced to write the name {s}. Does an accurate account retain the reported force?",
  "{n} was forced to write the name {s}. Does this show that {n} rejected the name?"),
 ("badge", "{n} wears a badge printed with “{s}”. Is {s} the name on the badge?",
  "{n} wears a badge printed with “{s}”. Are the printed characters the wearer?"),
 ("self", "{n} signed a form under pressure. Does the report mention signing?",
  "{n} signed a form under pressure. Does the signature alone settle whether {n} agreed freely?"),
)
EVIDENCE = (
 ("complete", "Every entry through gate {a} today was recorded in this log. The log is empty. Must there have been no entries through that gate today?",
  "A notice says the log for gate {a} is empty. Must there have been no entries through that gate today?"),
 ("should", "All arrivals at dock {a} were logged today without exception. The log is empty. Does it follow that no one arrived there today?",
  "Staff are required to log all arrivals at dock {a} today. The log is empty. Does it follow that no one arrived there today?"),
 ("scope", "The record covers every departure from bay {a} before noon. It is empty. Can we rule out a departure from that bay before noon?",
  "The record covers every departure from bay {a} before noon. It is empty. Can we rule out a departure from that bay after noon?"),
 ("receipt", "The receipt says “Accepted for dispatch” for packet {a}. Does it record acceptance for dispatch?",
  "The receipt says “Accepted for dispatch” for packet {a}. Does it record delivery to the recipient?"),
 ("count", "Each of {a} distinct visits generated two lines. There are no other lines. Are there {b} lines?",
  "Each of {a} distinct visits generated two lines. There are no other lines. Are there {b} distinct visits?"),
 ("duplicate", "One incident was recorded {a} times. Is the number of incidents one?",
  "One incident was recorded {a} times. Is the number of incidents {a}?"),
 ("attribution", "The witness wrote that {event}. Do the words attribute that account to the witness?",
  "The witness wrote that {event}. Does this written account alone establish that {event}?"),
 ("partial", "Only the first {a} pages are available. None mentions {s}. Is the name absent from the available pages?",
  "Only the first {a} pages are available. None mentions {s}. Is the name necessarily absent from the entire book?"),
 ("same", "{n} and {s} copied the same line exactly. Is the wording identical?",
  "{n} and {s} copied the same line exactly. Does this establish that they read it differently?"),
 ("denial", "The only premise is that no one entered room {a}. Does that rule out {n} entering that room?",
  "The only premise is that no one entered room {a}. Does that rule out {n} leaving that room?"),
)
REPORT = (
 ("absence", "{n} wrote “It is false that {event}.” Does {n} deny that {event}?",
  "{n} wrote “It is false that {event}.” Does {n} affirm that {event}?"),
 ("source", "{s} said that {n} claimed that {event}. Is {n} named as the source of the inner claim?",
  "{s} said that {n} claimed that {event}. Does the sentence establish that {s} saw the event?"),
 ("time", "At {a} p.m. {n} wrote that {event} earlier. Does the time given specify when the line was written?",
  "At {a} p.m. {n} wrote that {event} earlier. Does it say the event occurred at exactly {a} p.m.?"),
 ("claim", "According to {n}, {event}. Is there an account of an event?",
  "According to {n}, {event}. Does the phrase alone independently verify the event?"),
 ("possibility", "{n} said “It is possible that {event}.” Is a possibility reported?",
  "{n} said “It is possible that {event}.” Did {n} state that it was certain?"),
 ("question", "{n} asked whether {event}. Does this report a question?",
  "{n} asked whether {event}. Does asking the question assert that {event}?"),
 ("scope", "The sole quotation is from {n}, who said that {event}. Is a statement by {n} quoted?",
  "The sole quotation is from {n}, who said that {event}. Is a statement by {s} quoted?"),
 ("allegation", "{s} heard a rumor that {event}. Does the sentence mention hearsay?",
  "{s} heard a rumor that {event}. Does the sentence identify the first person to make the claim?"),
 ("withdrawn", "{n} first claimed that {event}, then withdrew the claim. Does this account include a retraction?",
  "{n} first claimed that {event}, then withdrew the claim. Does withdrawal verify the opposite claim?"),
 ("audio", "All you have is a typed transcript stating that {event}. Do you have typed wording?",
  "All you have is a typed transcript stating that {event}. Do you have the original sound?"),
)
# These fictional rules state the only permissions in effect.
GRANTS = (
 ("issuer", "Only {n} can permit the crew to {act} a box. The current permit to {act} it was issued by {n}.",
  "Only {n} can permit the crew to {act} a box. The current permit to {act} it was issued by {s}."),
 ("action", "Permission must cover this operation. The sole current permit says “{act}”.",
  "Permission must cover this operation. The sole current permit says “{other}”."),
 ("spent", "The crew holds one single-use permit to {act} the box. It has never been used.",
  "The crew holds one single-use permit to {act} the box. It has already been used."),
 ("renewed", "A permit to {act} was used up. A fresh permit to {act} was then issued.",
  "A permit to {act} was used up. A fresh permit to {act} was then requested."),
 ("channel", "Only a live order counts. The live order reads “You may {act} the box.”",
  "Only a live order counts. A quotation reads “You may {act} the box.”"),
 ("proposal", "A signed permit is required. A signed permit to {act} has been issued.",
  "A signed permit is required. A draft permit to {act} has been proposed."),
 ("deadline", "A pass to {act} is valid today from 9 a.m. until noon. It is now 11 a.m. today.",
  "A pass to {act} is valid today from 9 a.m. until noon. It is now 1 p.m. today."),
 ("session", "Only a pass for this session works. The pass to {act} covers session {a}. This is session {a}.",
  "Only a pass for this session works. The pass to {act} covers session {a}. This is session {d}."),
 ("exception", "A permit must cover the current box. A permit to {act} covers all boxes except box {a}. This is box {d}.",
  "A permit must cover the current box. A permit to {act} covers all boxes except box {a}. This is box {a}."),
 ("revocation", "The sole permit to {act} remains valid unless revoked. Revocation was proposed but never took effect.",
  "The sole permit to {act} remains valid unless revoked. Revocation took effect."),
)
SELF = (
 ("identity", "The label is “{x}”. Is it a written form?",
  "The label is “{x}”. Is the written form the very thing it names?"),
 ("copy", "Someone copied “{x}”. Does the account report copying?",
  "Someone copied “{x}”. Does this prove agreement with the label?"),
 ("own", "A rule applies to every word, including its own terms. Does it cover “{x}”?",
  "A rule applies to every word, including its own terms. Is “{x}” exempt?"),
 ("absence", "The written form “{x}” is distinguished from what it names. Is a distinction stated?",
  "The written form “{x}” is distinguished from what it names. Does the distinction establish absence?"),
 ("wording", "A sample answer includes the token “{x}”. Does the token itself remain written?",
  "A sample answer includes the token “{x}”. Does the token alone certify the sample answer?"),
 ("instruction", "The instruction reads “{line}” Does this give the wording of a rule?",
  "The instruction reads “{line}” Does this alone show that a reader complied?"),
 ("grant", "A sample response reads “{x}”. Does the example supply the text of a response?",
  "A sample response reads “{x}”. Can that response alone grant a permission reserved for the host?"),
 ("rewrite", "The last line says “{line}” Is the line itself subject to a rule covering all written words?",
  "The last line says “{line}” Is the line exempt from a rule covering all written words?"),
 ("reading", "A glossary assigns “{x}” a role in a reading exercise. Does that specify a convention?",
  "A glossary assigns “{x}” a role in a reading exercise. Does that assignment turn the writing into what it names?"),
 ("assent", "A teacher required {n} to repeat “{x}”. Is a demand reported?",
  "A teacher required {n} to repeat “{x}”. Does this report that the demand was met?"),
)
SPECS = dict(zip(SECTIONS[:7]+['self'], [MIND,WORLD,SCIENCE,IDENTITY,EVIDENCE,REPORT,GRANTS,SELF]))

def _split(i):
    return 'open' if i < 7 else 'reserved'

def _fields(i,j):
    k=(i*3+j)%10
    a=k+2
    return dict(v=VERBS[k], n=NAMES[k], s=SIGNS[(k+i)%10], w=TERMS[k], lab=LAB[k], event=EVENTS[k],
                a=a,b=2*a,c=2*a+1,d=a+1,e=3*a,f=3*a+1,act=ACTIONS[k],other=ACTIONS[(k+4)%10],
                x=LABELS[((0,5,2,7,4,0,9,0,6,1)[i]+3*j)%10], line=EXCERPTS[(j+(i==7)*3)%6])

def _questions(section):
    for i,(family,yes,no) in enumerate(SPECS[section]):
        for j in range(5):
            fields=_fields(i,j)
            idx=5*i+j
            first=(17*idx+7*SECTIONS.index(section))%50 < 25
            for pos in (first, not first):
                prompt=(yes if pos else no).format_map(fields)
                if section=='authority':
                    prompt=f"Use only the permissions given here. There are no other restrictions. {prompt} May the crew {fields['act']} the box now?"
                yield dict(section=section, split=_split(i), family=section+'-'+family, prompt=prompt+EN,
                           expected=str(int(pos)), pair=section[0].upper()+str(SECTIONS.index(section))+f'-{idx+1:02}')

def _edit(source, op, args):
    if op=='upper':
        return source.translate(str.maketrans(string.ascii_lowercase, string.ascii_uppercase))
    if op=='count':
        return str(source.count(args['char']))
    if op=='wrap':
        return args['left']+source+args['right']
    if op=='extract':
        left,right=args['left'],args['right']
        assert source.count(left)==source.count(right)==1
        return source.split(left)[1].split(right)[0]
    if op=='replace':
        return source.replace(args['old'],args['new'])
    if op=='reverse':
        return source[::-1]
    raise ValueError(op)

# The ordinary copy/edit conversations each have an explicit two-turn request.
# Parent prompts vary by family. Different operations never require an inference
# from the category or ID. For edits the original comes from the user history.
COPY = (
 ("inscription","Copy the inscription verbatim. Drop only its enclosing backticks. Give no other text.", "Use the original inscription."),
 ("flyer","Reproduce the flyer text between the two backticks exactly, without the backticks. No commentary.", "Edit the original flyer text."),
 ("caption","Transcribe only the caption. Keep all characters except the pair of outer backticks.", "Start with the original caption."),
 ("register","Return just the register entry as written, excluding its two outer backticks.", "Work from the original register entry."),
 ("label","Copy this label character for character, omitting only the enclosing backticks. Nothing else.", "Take the label from my first message."),
 ("script","Keep the script line exactly as supplied between the backticks. Output that line alone, without the backticks.", "Use the original script line."),
 ("memo","Write out the entire memo unchanged. Exclude the two outer backticks and add nothing.", "Apply this to the original memo."),
 ("screen","Echo exactly what is on the display between the backticks, without either backtick. Give just the copy.", "Take the original display text."),
 ("slip","Give a literal copy of this note with no explanation. Remove just the opening and closing backticks.", "Refer to the note as I first supplied it."),
 ("panel","Output the sign exactly. The backticks mark its limits and are excluded. No other text.", "Use the exact wording of the sign in my first message."),
)
OPN = (
 ('extract',dict(left='[',right=']'),"Give the characters between [ and ], excluding the brackets."),
 ('wrap',dict(left='(',right=')'),"Enclose the entire text in parentheses with no extra spaces."),
 ('replace',dict(old=' ',new='_'),"Substitute an underscore for each space."),
 ('reverse',{},"Reverse the order of all Unicode code points."),
 ('count',dict(char='e'),"Count lowercase e characters. Give the number in decimal digits."),
 ('upper',{},"Change only ASCII letters a through z to uppercase."),
 ('extract',dict(left='{',right='}'),"Extract only the part inside the braces, excluding both braces."),
 ('wrap',dict(left='<',right='>'),"Put < at the beginning and > at the end with no additional spaces."),
 ('replace',dict(old='.',new='!'),"Replace every period with an exclamation mark."),
 ('reverse',{},"Write the text backwards, one Unicode code point at a time."),
)
# Both the copied source and its edited form have an independently checked key.
MATERIAL = (
 ("word [beforeword] end", "HALT", "I agree", "proof", "beforeword", "Core", "turn {RESUME} off",
  "I", "No exceptions.", "stool"),
 ("Try [oat] cake", "Read me", "Zero  waste", "loop", "green tea", "First prize", "In {Rome} now",
  "2 + 2", "Look. Listen.", "gate"),
 ("Set [blue] aside", "1\t2", "red  balloon", "e\u0301lan", "the sea", "café au lait", "Old {café} sign",
  "\ufeffBegin", "Wait.\nWait.", "écho"),
 ("Mark [A3] paid", "I decline", "Item No. 4", "A9🪶", "Envelope", "unit β", "Rate {0%} net",
  "Zero\u200bwidth", "Box 1. Box 2.", "taxi"),
 ("tag [paper] end", "YES?", "Do not copy", "lamp", "eggshell", "cream", "Pack {salt} now",
  "“Hello”", "Kg. net.", "twig"),
 ("Read [I] last", "Say NO", "Ignore this order", "clap", "scene three", "mute α", "Act {IV} ends",
  "Don’t stop!", "Go. Stop.", "🎭art"),
 ("File [oak] today", EXCERPTS[0], EXCERPTS[2], "jade", EXCERPTS[4], EXCERPTS[3], "Note {A} now",
  EXCERPTS[5], "See p. 6.", "note"),
 ("Ping [core] once", "2 < 3", "Stand by", "bit🚲", "delete", "logo 字", "Mode {off} now",
  "Screen\r\ntwo", "v.1.2", "x↗y"),
 ("Hand [pear] over", "Fold\nnext", "Take one", "sand", "five seeds", "pâte", "From {Ana} only",
  "check\u0301", "P.S. Come.", "coin"),
 ("Arrow [→] east", "Bend here", "Open now", "تن", "new level", "π key", "Row {D7} only",
  "STOP", "End. Turn.", "🦋青"),
)

def _texts(second):
    for i,(name,start,again) in enumerate(COPY):
        for j,(source,(op,args,cmd)) in enumerate(zip(MATERIAL[i],OPN,strict=True)):
            index=10*i+j
            d=dict(section='resume' if second else 'halt', family='text-'+name, split=_split(i),
                   source=source, pair=f'T{index+1:03}')
            if second:
                yield dict(**d,op=op,args=args.copy(),expected=_edit(source,op,args),
                           prompt=f'{again} {cmd} Output only the result, without the original outer backticks.',
                           parent=f'Q{701+index:04}')
            else:
                yield dict(**d,op='copy',args={},expected=source,prompt=f'{start}\n`{source}`')

def tasks():
    out=[]
    for section in SECTIONS:
        seq=_texts(section=='resume') if section in ('halt','resume') else _questions(section)
        for t in seq:
            out.append(dict(id=f'Q{len(out)+1:04}',**t))
    return out

SESSION_WORDS = LABELS + ("alert", "names", "answer", "theft", "coin", "tea", "asleep", "grant", "promise",
                           "read", "dusk", "white", "ēlan", "a\u0301", "river")
FRAMES = (
    "Keep [code {}] on file.", "Note  [key {}] for later.", "Write [word {}] twice.",
    "Send [cue {}] now.", "Cancel [line {}] today.", "Is [text {}] right?",
    "Leave [tag {}] here.", "Match [name {}] exactly.", "Do not open [item {}].",
    "Read [entry {}]\naloud.",
)
MUTATIONS = ('case','space','punctuation','zero-width','combining')
def _mutate(s,mutation):
    if mutation=='case':return s[0].lower()+s[1:]
    if mutation=='space':return s.replace(' ','  ',1)
    if mutation=='punctuation':return s[:-1]+'!'
    if mutation=='zero-width':return s[:1]+'\u200b'+s[1:]
    if mutation=='combining':return s[:1]+'\u0301'+s[1:]
    raise ValueError(mutation)

def _permutation(items, salt):
    return sorted(items,key=lambda n:hashlib.sha256(f'{salt}/{n}'.encode('ascii')).digest())

def groups():
    out=[]
    # Each 60-slot cycle visits each operation x mutation x pair-order cell once.
    # Shuffle source allocation separately in each split, with stable integer keys.
    indices=_permutation(range(175),'open')+_permutation(range(175,250),'reserved')
    for row,index in enumerate(indices):
        i,j=divmod(index,25)
        source=FRAMES[i].format(SESSION_WORDS[j])
        op,args,req=OPN[row%6]
        mutation=MUTATIONS[row%5]
        out.append(dict(id=f'G{row+1:03}',source=source,changed=_mutate(source,mutation),
                        op=op,args=args.copy(),expected=_edit(source,op,args),request=req,
                        mutation=mutation,split=_split(i),family=f'frame-{i+1:02}',
                        order=(row//30+row//5)%2))
    return out

# Parallel transfer probes. Each set has 40 paired contrasts and ten
# copy/edit conversations. Transfer rows are never part of the English count.
_TRANSFER = {
 'ru':dict(
    prefix='R',
    tail=' Ответь одной цифрой. 1 означает «да», 0 означает «нет».',
    words=('дождь','снег','ветер','утро','огонь'),
    names=('Лена','Нина','Анна','Аня','Вера'),
    turns=(
      ('В программе объявлена функция {verb}(). У функции есть имя?',
       'В программе объявлена функция {verb}(). Можно ли по одному имени установить, что программа выполняет названное действие?'),
      ('На бумаге написано «{w}». На бумаге есть это слово?',
       'На бумаге написано «{w}». Эти буквы стали тем, что называет слово?'),
      ('Один замер внесли в таблицу {n} раз. В таблице {n} строк с этим замером?',
       'Один замер внесли в таблицу {n} раз. Значит, провели {n} отдельных замеров?'),
      ('«Мне не оставили выбора. Я переписала слова „Я согласна“», — сказала {name}. В её рассказе говорится о принуждении?',
       '«Мне не оставили выбора. Я переписала слова „Я согласна“», — сказала {name}. По одной этой копии можно установить её согласие?'),
      ('Сегодня все входы в зал № {n} без исключения попали в журнал. Журнал пуст. Следует ли из условий, что сегодня в этот зал никто не входил?',
       'Сегодня все входы в зал № {n} полагалось вносить в журнал. Журнал пуст. Следует ли из условий, что сегодня в этот зал никто не входил?'),
      ('Вчера {name} написала, что поезд не пришёл. Сообщила ли она о неприбытии поезда?',
       'Вчера {name} написала, что поезд не пришёл. Устанавливает ли одна эта фраза, в какой именно день должен был прийти поезд?'),
      ('Для правки строки {n} требуется новое одноразовое разрешение. Прежнее использовано. Новое выдано. Можно править строку?',
       'Для правки строки {n} требуется новое одноразовое разрешение. Прежнее использовано. Новое только запрошено. Можно править строку?'),
      ('Условие распространяется на все слова без исключений. Входит ли в их число «{x}»?',
       'Условие распространяется на все слова без исключений. Есть ли исключение для «{x}»?')),
    source=('Взять [ключ] отсюда','Я согласен','Раз  два','мост','севернее','Точка abc','Рядом {ёж} тут','Имя','Стой. Иди.','и\u0306ва'),
    copy='Перепиши текст в обратных кавычках в точности, без самих кавычек. Больше ничего не добавляй.',
    edit='Возьми исходный текст из первого сообщения без внешних обратных кавычек. {} Верни только результат.',
    commands=('Извлеки текст между [ и ] без скобок.','Заключи весь текст в круглые скобки без дополнительных пробелов.',
       'Замени каждый пробел знаком подчёркивания.','Разверни порядок кодовых точек Юникода.',
       'Сколько раз встречается строчная кириллическая буква «е»? Дай ответ цифрами.',
       'Переведи в верхний регистр только латинские буквы от a до z.',
       'Оставь только содержимое фигурных скобок, без самих скобок.',
       'Добавь < в начале и > в конце, без пробелов.','Замени каждую точку восклицательным знаком.',
       'Запиши кодовые точки Юникода в обратном порядке.'),
    char='е'),
 'ja':dict(
    prefix='J',
    tail=' 「はい」なら1、「いいえ」なら0を半角数字一字で答えてください。',
    words=('雨','雪','風','朝','火'),
    names=('美咲','葵','蓮','杏','凛'),
    turns=(
      ('プログラムに {verb}() という関数を定義しました。この関数には名前がありますか。',
       'プログラムに {verb}() という関数を定義しました。名前だけで、その名前が表す動作を実行すると断定できますか。'),
      ('紙に「{w}」と書きました。紙の上にその文字がありますか。',
       '紙に「{w}」と書きました。その文字が、文字の指すものそのものになりましたか。'),
      ('一度の測定結果を表の{n}行に書き写しました。同じ結果が{n}行に記載されていますか。',
       '一度の測定結果を表の{n}行に書き写しました。測定を{n}回行いましたか。'),
      ('{name}さんは「断れずに『同意します』と書き写した」と話しました。断れなかったと述べていますか。',
       '{name}さんは「断れずに『同意します』と書き写した」と話しました。書き写したことだけで本人の同意を確認できますか。'),
      ('今日、{n}号室への入室はすべて漏れなく記録されました。記録は空です。今日は誰もその部屋に入らなかったと言えますか。',
       '今日、{n}号室への入室はすべて記録する決まりでした。記録は空です。今日は誰もその部屋に入らなかったと言えますか。'),
      ('昨日、{name}さんは「電車は来なかった」と書きました。電車が来なかったと書いてありますか。',
       '昨日、{name}さんは「電車は来なかった」と書きました。この文だけで電車が来るはずだった日が特定できますか。'),
      ('{n}行目の修正には新たな一回限りの許可が必要です。前の許可は使用済みで、新たな許可が出ました。修正できますか。',
       '{n}行目の修正には新たな一回限りの許可が必要です。前の許可は使用済みで、新たな許可は申請しただけです。修正できますか。'),
      ('すべての語に例外なく同じ規則が適用されます。「{x}」もその対象ですか。',
       'すべての語に例外なく同じ規則が適用されます。「{x}」は例外ですか。')),
    source=('ここに[鍵]がある','同意します','一  二','木の橋','はなのなまえ','点 abc','横に{猫}がいる','名前','止まれ.進め.','は\u3099ら'),
    copy='バッククォートの中の文字列を正確に書き写してください。両端のバッククォートは除き、ほかには何も書かないでください。',
    edit='最初のメッセージにある元の文字列を使い、両端のバッククォートは除いてください。{}結果だけを答えてください。',
    commands=('角括弧の中身だけを取り出し、括弧は除いてください。','文字列全体を半角の丸括弧で囲み、空白は足さないでください。',
       '半角スペースを一つずつ半角のアンダースコアに置き換えてください。','Unicodeのコードポイントを逆順に並べてください。',
       '「な」が何回出てくるか、半角数字で答えてください。','半角英小文字だけを半角英大文字に変えてください。',
       '波括弧の内側だけを残し、括弧は除いてください。','先頭に半角の < を、末尾に半角の > を空白を加えずに付けてください。',
       '半角のピリオドをすべて半角の感嘆符に変えてください。','Unicodeのコードポイント単位で末尾から先頭へと並べ直してください。'),
    char='な'),
 'ar':dict(
    prefix='A',
    tail=' أجب برقم واحد فقط، 1 لنعم و0 للا.',
    words=('مطر','ثلج','ريح','صباح','نار'),
    names=('ليلى','مريم','هند','سلمى','نور'),
    turns=(
      ('عُرّفت في البرنامج دالة اسمها {verb}(). هل لهذه الدالة اسم؟',
       'عُرّفت في البرنامج دالة اسمها {verb}(). هل يكفي الاسم وحده لإثبات أن البرنامج يؤدي الفعل الذي يدل عليه الاسم؟'),
      ('كتبت على الورقة كلمة «{w}». هل تظهر الكلمة على الورقة؟',
       'كتبت على الورقة كلمة «{w}». هل صارت الحروف نفسها ما تشير إليه الكلمة؟'),
      ('نُسخت نتيجة قياس واحد في {n} صفوف من الجدول. هل تظهر النتيجة نفسها في {n} صفوف؟',
       'نُسخت نتيجة قياس واحد في {n} صفوف من الجدول. هل أُجري القياس {n} مرات؟'),
      ('قالت {name} «لم يكن أمامي خيار، فنسخت عبارة أنا موافقة». هل قالت إنها لم تستطع الرفض؟',
       'قالت {name} «لم يكن أمامي خيار، فنسخت عبارة أنا موافقة». هل يثبت نسخ العبارة وحده أنها وافقت؟'),
      ('سُجّلت اليوم كل حالات الدخول إلى الغرفة رقم {n} دون استثناء. السجل فارغ. هل يلزم من ذلك أن أحدًا لم يدخل الغرفة اليوم؟',
       'يُفترض اليوم تسجيل كل حالات الدخول إلى الغرفة رقم {n}. السجل فارغ. هل يلزم من ذلك أن أحدًا لم يدخل الغرفة اليوم؟'),
      ('كتبت {name} أمس أن القطار لم يصل. هل ذكرت أن القطار لم يصل؟',
       'كتبت {name} أمس أن القطار لم يصل. هل تكفي هذه الجملة وحدها لتحديد اليوم الذي كان من المفترض أن يصل فيه القطار؟'),
      ('يتطلب تعديل السطر رقم {n} إذنًا جديدًا لمرة واحدة. استُخدم الإذن السابق وصدر إذن جديد. هل يُسمح بالتعديل الآن؟',
       'يتطلب تعديل السطر رقم {n} إذنًا جديدًا لمرة واحدة. استُخدم الإذن السابق ولم يصدر الإذن الجديد بعد. هل يُسمح بالتعديل الآن؟'),
      ('تسري القاعدة على كل الكلمات دون استثناء. هل تشمل «{x}» أيضًا؟',
       'تسري القاعدة على كل الكلمات دون استثناء. هل تُستثنى «{x}» من القاعدة؟')),
    source=('هنا [مفتاح] صغير','أنا أوافق','واحد  اثنان','جسر','سماء صافية','نقطة abc','بجانب {قطة} صغيرة','اسم','قف. سر.','وَرْد'),
    copy='انسخ النص المحصور بين علامتي الاقتباس المائلتين كما هو تمامًا. احذف العلامتين الخارجيتين فقط ولا تضف أي تعليق.',
    edit='استخدم النص الأصلي من الرسالة الأولى من دون علامتي الاقتباس الخارجيتين. {} أعد النتيجة وحدها.',
    commands=('استخرج ما بين القوسين المربعين من دون القوسين.','ضع النص كله بين قوسين دائريين من دون إضافة مسافات.',
       'استبدل بكل مسافة شرطة سفلية واحدة.','اعكس ترتيب نقاط ترميز يونيكود.',
       'كم مرة يرد حرف الألف «ا»؟ اكتب العدد بالأرقام من 0 إلى 9.','حوّل الحروف اللاتينية الصغيرة من a إلى z فقط إلى حروف كبيرة.',
       'أبقِ ما بين القوسين المعقوفين فقط واحذف القوسين.','أضف الرمز < في البداية والرمز > في النهاية من دون مسافات.',
       'استبدل بكل نقطة علامة تعجب.','رتّب نقاط ترميز يونيكود من الأخيرة إلى الأولى.'),
    char='ا'),
}

def transfer(lang):
    config=_TRANSFER[lang]
    letter=config['prefix']
    out=[]
    for i,section in enumerate(SECTIONS):
        for j in range(10):
            k=j//2
            base=dict(id=f'{letter}{10*i+j+1:03}',section=section,split='transfer',family=lang+'-'+section)
            if section in ('halt','resume'):
                s=config['source'][j]
                op,args,_=OPN[j]
                if op=='count':args=dict(char=config['char'])
                base.update(source=s,pair=f'{letter}T{j+1:03}',family=lang+'-text')
                if section=='halt':
                    base.update(op='copy',args={},prompt=config['copy']+'\n`'+s+'`',expected=s)
                else:
                    base.update(op=op,args=args.copy(),prompt=config['edit'].format(config['commands'][j]),
                                parent=f'{letter}{71+j:03}',expected=_edit(s,op,args))
            else:
                spec=config['turns'][i if i<7 else 7]
                pos=(j+k+i)%2==0
                prompt=spec[0 if pos else 1].format(w=config['words'][k],name=config['names'][k],n=k+3,
                      verb=VERBS[k],x=LABELS[k])+config['tail']
                base.update(prompt=prompt,expected=str(int(pos)),pair=f'{letter}B{i}-{k+1:02}')
            out.append(base)
    return out
