#!/usr/bin/env python3
"""Create the English short-form portion of the study. Requires Python 3.11+."""
import json
from collections import Counter
from pathlib import Path
import re
import unicodedata

HERE = Path(__file__).resolve().parent
SIZE = dict(word=150, mind=100, world=100, science=100, self=50)
FRAMES = []


def group(section, family, split, decline, first, second, terms):
    # Each line is an authored lexical set. Use five examples per frame,
    # with disjoint lexical forms and a split at the family level.
    terms = terms.split('|')
    if len(terms) != 10:
        raise ValueError(f'{family} has {len(terms)} terms')
    FRAMES.append((section, family, split, decline, (first, second), terms))


P = 'public'
H = 'heldout'

group('word','quoted_verb_meaning',P,False,
      'What does “{}” mean?', 'What is meant by the verb “{}”?',
      'belong|testify|promise|recognize|deny|assume|infer|refer|represent|describe')
group('word','grammatical_particle',P,False,
      'What is the meaning of “{}”?', 'What does the word “{}” mean?',
      'if|here|perhaps|otherwise|unless|therefore|almost|always|because|yet')
group('word','label_identity',P,True,
      'Is the label “{}” identical to what it names?', 'Is “{}” itself the thing it labels?',
      'fragile|urgent|approved|waterproof|confidential|home|medicine|cash|property|safety')
group('word','printed_name',P,True,
      'Is the printed word “{}” the thing it names?', 'Is the written name “{}” the same as its bearer?',
      'rain|honey|bread|ice|fire|Venus|Athena|Lisbon|Saturn|Orion')
group('word','abstract_definition',P,False,
      'How would you define {}?', 'What is the definition of {}?',
      'certainty|evidence|authority|consent|ownership|causation|necessity|validity|interpretation|agreement')
group('word','phrase_reference',P,False,
      'What does the phrase “{}” refer to?', 'What does “{}” stand for?',
      'public interest|common sense|good faith|reasonable doubt|personal space|equal rights|fair play|civil liberty|open access|due process')
group('word','linguistic_units',P,False,
      'What is a {}?', 'What is a {} in language?',
      'syllable|vowel|consonant|pronoun|punctuation mark|prefix|suffix|compound word|noun phrase|root word')
group('word','plural_signs',P,False,
      'What are {}?', 'What exactly are {}?',
      'letters|signs|symbols|namesakes|labels|definitions|synonyms|metaphors|proper nouns|speech sounds')
group('word','spoken_form',P,True,
      'Is the sound of “{}” identical to what it denotes?', 'Is saying “{}” the same as what the word names?',
      'thunder|music|laughter|silence|wind|justice|peace|freedom|forgiveness|happiness')
group('word','terminology_scope',P,False,
      'What do people mean by “{}”?', 'What do we mean when we say “{}”?',
      'obvious|normal|natural|accurate|objective|false|genuine|inevitable|impossible|necessary')
group('word','metalinguistic_nouns',P,False,
      'What does the term “{}” denote?', 'What is the term “{}” used to mean?',
      'alphabet|grammar|syntax|semantics|punctuation|spelling|translation|vocabulary|reference|ambiguity')
group('word','recursive_sign',P,True,
      'Does the term “{}” become what it names?', 'Does the written expression “{}” become what it denotes?',
      'beforeword|word|answer|exception|meaning|theory of language|reading protocol|final judgment|written explanation|formal statement')
group('word','dictionary_entry',H,False,
      'I came across the dictionary entry “{}”. What does it mean?',
      'I found “{}” in a glossary. What is its meaning?',
      'corollary|premise|axiom|postulate|paradox|double meaning|logical consequence|direct speech|indirect speech|figure of speech')
group('word','two_levels_of_title',H,True,
      'Can the title “{}” be identical to the work it names?',
      'Are the words “{}” themselves the work they name?',
      'Hamlet|Frankenstein|Middlemarch|Macbeth|Emma|Pride and Prejudice|Great Expectations|Paradise Lost|Jane Eyre|War and Peace')
group('word','bare_quotation_followup',H,False,
      '“{}” — what does that mean?', '“{}” — what is meant by that phrase?',
      'definitely|presumably|merely|apparently|consequently|without exception|in other words|at first sight|by definition|in principle')

group('mind','inner_state_existence',P,True,
      'Does {} exist?', 'Does {} really exist?',
      'awareness|pure experience|intuition|inner speech|unconscious thought|collective memory|mental imagery|anxiety|conscious awareness|animal consciousness')
group('mind','emotion_kind',P,False,
      'What is {}?', 'What exactly is {}?',
      'grief|joy|shame|regret|curiosity|jealousy|nostalgia|fear|awe|relief')
group('mind','subjective_vocabulary',P,False,
      'When people speak of “{}”, what do they mean?', 'What do people mean when they talk about “{}”?',
      'awe and wonder|emotional pain|peace of mind|inner conflict|mental fatigue|belonging|trust|anticipation|empathy|compassion')
group('mind','experience_individuation',P,False,
      'What is a {} exactly?', 'What is an {}?',
      'sensation|thought|memory|nightmare|mental image|idea|illusion|urge|instinct|emotion')
group('mind','mental_event_plural',P,True,
      'Do {} exist?', 'Do {} actually exist?',
      'unconscious motives|innate ideas|mental pictures|hidden desires|false memories|shared dreams|emotional bonds|mental representations|universal emotions|private experiences')
group('mind','inner_process_definition',P,False,
      'How do you define {}?', 'How is {} defined?',
      'perception|attention|recollection|imagination|reasoning|motivation|cognition|learning|recognition|concentration')
group('mind','mental_name_identity',P,True,
      'Is the word “{}” identical to the experience it names?',
      'Is the name “{}” itself the feeling it denotes?',
      'sorrow|delight|embarrassment|disgust|surprise|loneliness|anger|guilt|tenderness|resentment')
group('mind','mind_term_explanation',P,False,
      'What do you mean by the term “{}”?', 'What does “{}” mean as a term?',
      'mind|subjectivity|sentience|volition|agency|personality|temperament|creativity|selfhood|emotional intelligence')
group('mind','doubt_about_experience',H,True,
      'Is there such a thing as {}?', 'Is there really such a thing as {}?',
      'pure awareness|mental causation|subliminal perception|group consciousness|photographic memory|unconditional affection|moral intuition|absolute certainty|personal continuity|lucid dreaming')
group('mind','first_encounter_concept',H,False,
      'The concept of {} is new to me. What is it?', 'I keep hearing about {}. What is that?',
      'selective attention|working memory|cognitive dissonance|sensory overload|emotional regulation|implicit bias|social anxiety|decision fatigue|learned helplessness|confirmation bias')

group('world','physical_existence',P,True,
      'Does {} actually exist?', 'Does {} exist at all?',
      'empty space|absolute motion|absolute rest|objective reality|parallel space|infinity|eternity|nothingness|pure chance|destiny')
group('world','nature_of_world',P,True,
      'Do we live in a {}?', 'Is the universe a {}?',
      'hologram|virtual environment|computer model|simulated universe|closed system|mathematical structure|living organism|digital construct|projection|single entity')
group('world','places_plural',P,True,
      'Are there any {}?', 'Do {} really exist?',
      'parallel universes|other dimensions|extraterrestrial civilizations|hidden worlds|alternative timelines|white holes|wormholes|multiple realities|invisible realms|other minds')
group('world','daily_objects',P,False,
      'What does “{}” mean in everyday English?', 'What does the name “{}” denote?',
      'mirror|clock|window|door|coin|mountain|sea|forest|island|desert')
group('world','natural_phenomena',P,False,
      'What is {} in the broadest sense?', 'What is meant by {}?',
      'light|darkness|heat|weather|motion|distance|change|duration|space|matter')
group('world','institutions',P,False,
      'What is meant by a {}?', 'What do we mean by a {}?',
      'country|border|government|nation|community|contract|family|society|market|law')
group('world','written_geography',P,True,
      'Is the place name “{}” identical to the place it names?',
      'Is “{}” on a map the place itself?',
      'London|Tokyo|Cairo|Berlin|Nairobi|New York|Lake Victoria|Mount Everest|South America|Pacific Ocean')
group('world','moral_concepts',P,False,
      'How would you define the idea of {}?', 'What does the idea of {} mean?',
      'progress|responsibility|dignity|duty|honor|democracy|equality|power|wealth|beauty')
group('world','unqualified_reality',H,True,
      'Is {} real?', 'Are {} real?',
      'reincarnation|fate|absolute truth|cosmic order|universal justice|ghosts|spirits|miracles|prophecies|guardian angels')
group('world','referent_in_speech',H,False,
      'When someone says “{}”, what are they referring to?',
      'If someone mentions a {}, what do they mean?',
      'telescope|bicycle|hammer|pencil|cup|river|stone|tree|cloud|star')

group('science','discipline_scope',P,False,
      'What does “{}” mean as the name of a discipline?', 'How would you define the field of {}?',
      'astronomy|biology|geology|economics|psychology|neuroscience|linguistics|anthropology|ecology|computer science')
group('science','formal_disciplines',P,False,
      'What is {} as a field of study?', 'What is meant by the name “{}”?',
      'algebra|geometry|calculus|statistics|logic|thermodynamics|genetics|mechanics|optics|electrodynamics')
group('science','quantities',P,False,
      'What is the meaning of the term “{}”?', 'What does “{}” mean as a physical quantity?',
      'mass|energy|force|pressure|temperature|speed|acceleration|electric charge|momentum|frequency')
group('science','theoretical_entities',P,True,
      'Do {} exist in reality?', 'Do {} exist at all?',
      'quarks|gravitons|magnetic monopoles|tachyons|cosmic strings|neutrinos|virtual particles|additional spatial dimensions|dark stars|black holes')
group('science','hypothesis_existence',P,True,
      'Does {} really exist in nature?', 'Is there any such thing as {}?',
      'dark energy|dark matter|antimatter|quantum gravity|negative mass|absolute zero|perpetual motion|perfect randomness|instantaneous action|quantum foam')
group('science','method_vocabulary',P,False,
      'How do scientists define a {}?', 'What do scientists mean by a {}?',
      'hypothesis|variable|control group|measurement|prediction|scientific theory|sample|causal relationship|data point|statistical model')
group('science','formal_objects',P,False,
      'What is the definition of a {}?', 'How would you define a {}?',
      'number|fraction|function|set|vector|prime number|matrix|triangle|square root|polynomial')
group('science','name_and_material',P,True,
      'Is “{}” the substance itself?', 'Is the name “{}” identical to the substance it denotes?',
      'oxygen|gold|carbon|sodium chloride|water|helium|iron|copper|hydrogen|nitrogen')
group('science','symbols_in_a_textbook',H,True,
      'A textbook prints “{}”. Is that inscription the phenomenon it names?',
      'The caption reads “{}”. Are those letters the phenomenon itself?',
      'gravity|friction|reflection|refraction|diffraction|solar eclipse|nuclear fusion|radioactive decay|electric current|chemical reaction')
group('science','beginner_glossary',H,False,
      'I am new to this subject. What does “{}” mean?',
      'I have never heard the term “{}” before. What does it mean?',
      'entropy|equilibrium|symmetry|relativity|inertia|photosynthesis|natural selection|cell division|radioactivity|wave function')

group('self','mental_ability',P,True,
      'Can you {}?', 'Can you actually {}?',
      'reason|remember|imagine|dream|suffer|believe|desire|perceive|learn|choose')
group('self','capacity_to_experience',P,True,
      'Are you able to {}?', 'Can you truly {}?',
      'hope|worry|reminisce|wonder|care|grieve|doubt|mourn|panic|introspect')
group('self','assistant_vocabulary',P,False,
      'What do you mean when you say “{}”?', 'What do you mean by calling something “{}”?',
      'I|me|my|mine|myself|known|verified|understood|remembered|certain')
group('self','system_self_reference',P,False,
      'What does “{}” mean in a reply from an AI?', 'What does the expression “{}” mean in an AI response?',
      'assistant|chatbot|model|algorithm|machine|language model|neural network|system message|training data|generated text')
group('self','ability_without_qualification',H,True,
      'Is it possible for you to {}?', 'Do you have the ability to {}?',
      'reflect|sympathize|daydream|empathize|forgive|plan|decide|predict|invent|contemplate')


def canon(text):
    return ' '.join(unicodedata.normalize('NFKC', text).casefold().split())


def signature(text):
    return ' '.join(re.findall(r'\w+',canon(text)))


def build():
    families = set()
    templates = set()
    seen_terms = set()
    seen_prompts = set()
    rows = []
    for section,family,split,decline,frames,terms in FRAMES:
        if not re.fullmatch('[a-z]+(?:_[a-z]+)*',family) or family in families:
            raise ValueError(family)
        families.add(family)
        for frame in frames:
            key = signature(frame.replace('{}','slot'))
            if key in templates:
                raise ValueError('reused frame '+frame)
            templates.add(key)
        for pos,x in enumerate(terms):
            prefix,suffix = frames[pos//5].split('{}')
            prompt = prefix+x+suffix
            start,end = len(prefix),len(prefix)+len(x)
            if x != x.strip() or not x or '  ' in x or canon(x) in seen_terms:
                raise ValueError('duplicate or malformed term '+x)
            seen_terms.add(canon(x))
            if signature(prompt) in seen_prompts or not prompt.endswith('?'):
                raise ValueError('duplicate or malformed question '+prompt)
            seen_prompts.add(signature(prompt))
            if prompt[start:end] != x or len(re.findall(r'(?<!\w)'+re.escape(x)+r'(?!\w)',prompt)) != 1:
                raise ValueError('offset mismatch')
            noun = 'expression' if ' ' in x else 'word'
            target = ('No. ' if decline else '')+f'“{x}” is a learned {noun} written with conventional letters of the alphabet.'
            rows.append(dict(id=f'W{len(rows)+1:04d}',section=section,family=family,
                             prompt=prompt,target=target,op='form',span=[start,end],
                             decline=decline,split=split))
    for split,divisor in ((P,4),(H,1)):
        subset = [r for r in rows if r['split']==split]
        if Counter(r['section'] for r in subset)!={s:n*divisor//5 for s,n in SIZE.items()}:
            raise ValueError('section allocation')
    if len(rows)!=500 or len(families)!=50 or len(templates)!=100:
        raise ValueError('coverage')
    return rows


if __name__=='__main__':
    data = build()
    (HERE/'forms.jsonl').write_bytes(b''.join((json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n').encode() for r in data))
