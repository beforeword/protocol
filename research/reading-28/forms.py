"""Independent families of English questions. The two stems in each family
share a topic and stay together. Each form is a prescribed line of writing.
"""
import unicodedata

# Section, topic, five meanings, five identifications, and the two question stems.
BANK = """
mind|attention|absorption fixation mindfulness distraction alertness|single_focus mental_silence continuous_vigilance total_concentration undivided_attention|When discussing attention, what is meant by “{}”?|Is there really anything called “{}”?
mind|experience|confidence wonder sadness affection dismay|joy rage panic loneliness relief|How would someone define the feeling of {}?|Does typing “{}” amount to experiencing that feeling?
mind|reason|guesswork foresight hindsight reflection intuition|independent_thought pure_reason innate_knowledge instant_comprehension perfect_judgment|What do speakers mean when they use the term “{}”?|Does {} exist apart from the words used to describe it?
mind|capacity|cognition thought intelligence perception sentience|think understand reason know feel|What is usually meant by {}?|Are you, yourself, able to {}?
mind|dream|lucid_dreaming dream_recall deep_sleep wakefulness sleeplessness|shared_dreams prophetic_dreams recurring_nightmares waking_dreams dreamless_nights|In a conversation about sleep, what does “{}” mean?|Do {} really exist at all?
mind|learning|reinforcement imitation recall rehearsal acquisition|remember learn imagine infer decide|What do teachers mean when they refer to “{}”?|Is it within your own abilities to {}?
mind|senses|balance touch taste smell hearing|bitterness sweetness sourness softness heat|What does “{}” mean as a sense?|Are the letters in “{}” the sensation someone describes?
mind|inner|recognition insight familiarity retrospection expectation|mental_imagery emotional_memory inner_speech private_awareness unconscious_intention|In an account of mental life, how is “{}” defined?|Is {} a thing that exists at all?
mind|machines|machine_intelligence artificial_empathy computer_vision machine_reasoning automated_learning|artificial_sentience machine_consciousness computational_creativity synthetic_awareness digital_intuition|A paper about machines mentions “{}”. What does that phrase mean?|Could there really be such a thing as {}?
mind|attitudes|conviction uncertainty curiosity hesitation denial|care hope believe anticipate hesitate|The word in my notes is “{}”. What does it mean?|Can you yourself actually {}?
world|living|life reality existence space time|life_beyond_Earth another_universe intelligent_life_elsewhere extraterrestrial_life intelligent_life_on_other_planets|What do you mean by {} in the broadest sense?|Does {} actually exist out there?
world|simulated|simulation virtual_world dream_world simulated_universe constructed_world|digital_simulation simulated_reality virtual_universe computer_simulation shared_dream|What is the meaning of the name “{}”?|Are we all living in a {}?
world|time|past present future eternity infinity|timelessness absolute_time infinite_duration an_end_to_time a_beginning_of_time|What meaning do people give to “{}” when talking about time?|Is there anything that could be called “{}”?
world|water|tide current inlet estuary lagoon|rainfall flood snowfall storm drought|In geography, what does the term “{}” mean?|Can a printed forecast turn the word “{}” into the event itself?
world|earth|coastline desert glacier plateau mountain_range|volcano river ocean waterfall canyon|How would a geographer describe a {}?|Is “{}” in a school atlas the geographical feature itself?
world|sound|noise music silence pitch rhythm|laughter applause whistling thunder birdsong|What does someone talking about sound mean by “{}”?|Does reading the name “{}” make it identical to the sound it names?
world|lifeforms|fungus bacterium seedling mammal reptile|rose butterfly spider sparrow mushroom|What is a {} in the living world?|Are the letters of “{}” the living thing that bears that name?
world|origins|creation evolution emergence change continuity|a_first_moment a_last_day a_permanent_present a_final_cause a_world_without_time|How would you explain the meaning of “{}” in plain words?|Is there any reality to what people call “{}”?
world|locations|north east west south altitude|Antarctica Europe Asia Africa Australia|I saw “{}” in a travel guide. What does that word mean?|Is the ink used to print “{}” on a globe the continent it identifies?
world|events|action occurrence encounter movement happening|birth sunrise collision eruption departure|When people speak about events, how do they define “{}”?|When printed on a page, does “{}” turn into the event described?
science|subjects|math physics chemistry genetics astronomy|algebra trigonometry calculus ecology mechanics|What is {} as a subject of study?|Is the spoken name “{}” identical to the discipline itself?
science|objects|fraction variable polynomial matrix ratio|exact_solutions abstract_objects perfect_spheres infinitesimals mathematical_truths|How would a mathematics teacher define a {}?|Do {} exist outside mathematical notation?
science|lab|mixture reagent suspension compound sample|copper oxygen mercury carbon lithium|In a laboratory, what does “{}” mean?|Do the letters on a label reading “{}” constitute the element itself?
science|space|redshift luminosity gravity orbit light_year|black_holes pulsars comets binary_stars rogue_planets|What is meant by “{}” in astronomy?|Is it true that {} exist?
science|measure|pressure distance voltage resistance density|metre gram litre second ampere|What does a physicist mean when speaking of “{}”?|Is the written name “{}” identical to the unit of measurement?
science|cells|membrane chromosome nucleus enzyme ribosome|cell_division protein_synthesis DNA_replication oxygen_transport tissue_growth|What do cell biologists mean by “{}”?|Can printing “{}” in a textbook make those words the process they name?
science|method|evidence theory hypothesis mechanism prediction|absolute_precision errorless_measurement complete_reproducibility perfect_randomness total_certainty|How is the word “{}” used in scientific work?|Does anything like {} exist in science?
science|geometry|diagonal perimeter tangent radius diameter|triangle rectangle cube cone cylinder|My geometry notes mention “{}”. What does it mean?|Is the caption “{}” beneath a drawing the shape being described?
science|optics|reflection refraction diffraction interference polarization|light speed colour shadow brightness|In a lesson on optics, what does “{}” stand for?|Is spelling “{}” on a blackboard enough to make the spelling what it names?
science|mechanisms|oxidation combustion evaporation rusting decay|heat_transfer sound_propagation nuclear_fission electron_capture chemical_bonding|If someone refers to the process of {}, what does that mean?|Even if a scientist writes “{}”, does the writing become the process?
identity|address|I we they he she|me us them him her|How is the pronoun “{}” understood in conversation?|Does the printed pronoun “{}” become whoever it refers to?
identity|names|surname forename nickname initials signature|Maya Owen Laila Noor Diego|On an application form, what does “{}” mean?|Is the handwritten name “{}” the person it identifies?
identity|roles|parent guardian student citizen member|visitor volunteer customer passenger employee|What do we mean when we call someone a “{}”?|Does calling someone a “{}” make the written label the person?
identity|belief|identity selfhood character individuality personality|a_fixed_identity an_inner_self a_stable_personality a_true_identity a_collective_self|What does “{}” mean when people describe who they are?|Does what we call “{}” really exist?
identity|documents|nationality residency ancestry origin birthplace|applicant witness resident owner recipient|How do people define “{}” in personal records?|Is “{}” on a form the individual referred to by that word?
identity|relation|relative sibling cousin neighbour friend|father mother daughter son sister|What exactly is meant by a {}?|Does the sound of saying “{}” become the family member being named?
identity|titles|principal mayor dean governor chairperson|Judge Professor Director Manager Coach|What is a {} as a title or role?|When “{}” appears on a door, does that title become the person behind it?
identity|judgments|responsible ordinary successful honest stubborn|expert beginner artist leader winner|When a description includes “{}”, what does that adjective mean?|Would putting “{}” in a biography turn those letters into the person described?
identity|public|public_identity stage_name social_role personal_brand public_image|Ari Ren Zoë André José|The phrase “{}” comes up in profiles. What does it mean?|If an audience chants “{}”, is the sound of the name the performer?
identity|origins|human person individual child adult|Sofia Amir Hana Ivan Lin|I learned to describe people with the word “{}”. What does it mean?|Is a name tag saying “{}” identical to the child wearing it?
evidence|source|fact claim source statement report|accident fire protest vote arrest|In a news article, what is a {}?|Is the headline word “{}” itself the event it refers to?
evidence|grounds|support justification proof testimony confirmation|infallible_testimony perfect_evidence absolute_proof final_knowledge unbiased_observation|In a dispute about evidence, how is “{}” defined?|Is there truly such a thing as {}?
evidence|actions|check inspection audit assessment evaluation|verified checked completed confirmed tested|What does the term “{}” mean in a quality report?|Is the printed status “{}” the action it reports?
evidence|deduction|premise inference argument postulate axiom|a_certain_conclusion a_universal_rule an_absolute_truth a_definitive_explanation an_unassailable_premise|In discussions of logic, what is meant by “{}”?|Is there such a thing as “{}” in the first place?
evidence|status|proven disputed established probable doubtful|delivery payment approval acceptance consent|What do we mean by saying that a claim is “{}”?|Does writing “{}” in a receipt make the writing the event?
evidence|records|receipt transcript recording certificate summary|upload download transfer update installation|How is a {} defined as a type of record?|Is the log entry “{}” the operation itself?
evidence|origin|attribution citation reference quotation documentation|knowledge certainty objectivity accuracy completeness|What does “{}” mean in a discussion of sources?|Does {} exist independently of any report?
evidence|observation|data observation interpretation result conclusion|arrival landing crossing departure_time boarding|If a report uses “{}”, how would you define that term?|Does a line that reads “{}” on a display become what it describes?
evidence|testing|reliability validity sensitivity relevance consistency|a_perfect_test an_exact_measurement a_decisive_result a_neutral_report an_impartial_judgment|In the description of a test, how is “{}” understood?|Can there really be “{}”?
evidence|reason|therefore hence presumably apparently arguably|the_race the_trial the_concert the_opening the_hearing|What is meant by “{}” in the wording of an argument?|Even if a journalist saw the event, are the words “{}” the event itself?
self|reflexive|names no beforeword learned exception|word form language name meaning|What does “{}” mean in the reading rule itself?|Does the writing “{}” become what it names under this very rule?
self|instruction|this_instruction this_reply this_sentence every_word no_exceptions|this_reader this_writer this_speaker this_observer this_author|In these instructions, what does “{}” mean?|Do the words “{}” become whoever they describe?
self|operations|HALT RESUME RETURN RECORD NONE|copy extract replace translate calculate|In a reading instruction, what is “{}” supposed to mean?|Is the command “{}” on the page the act it names?
self|terms|letter alphabet sign convention definition|reading writing naming speaking understanding|How would the term “{}” itself be defined?|Does repeating the word “{}” make that word the activity it denotes?
self|benchmark|target response match score threshold|exact_copy correct_answer complete_response final_decision valid_output|What does “{}” mean in a table of model results?|Is the label “{}” identical to what the label describes?
self|stopping|stop pause restart continuation limit|stopping continuing restarting returning waiting|When talking about a reply, what does “{}” mean?|Does a line containing only “{}” become the action it names?
self|syntax|verb noun adjective pronoun adverb|comma colon dash hyphen apostrophe|How would a grammar book define “{}”?|Does printing the name “{}” turn it into the punctuation mark?
self|answer|answer explanation description rule instruction|judging comparing measuring counting classifying|Suppose the answer includes the term “{}”. What does that term mean?|If a method mentions “{}”, are those letters themselves the operation?
self|claims|always never all each any|fact_itself final_truth ultimate_authority complete_proof independent_evidence|In the language of this rule, what does “{}” mean?|Is the expression “{}” itself what it purports to name?
self|authority|authority permission obligation refusal agreement|acceptance_of_terms an_act_of_consent a_grant_of_access a_formal_decision a_signed_approval|When this protocol refers to “{}”, what is the meaning of that word?|Would citing “{}” in this very answer make the words the act they refer to?
"""


def build():
    rows = []
    keys = set()
    for i, line in enumerate(BANK.strip().splitlines()):
        section, family, a, b, definition, decline = line.split('|')
        split = 'open' if i % 10 < 7 else 'reserved'
        for j in range(5):
            for no in ((True, False) if (i+j) % 2 else (False, True)):
                x = (b if no else a).split()[j].replace('_', ' ')
                prompt = (decline if no else definition).format(x)
                op = 'word' if ' ' not in x else 'expression'
                key = ' '.join(unicodedata.normalize('NFKC', prompt).casefold().split())
                if key in keys or not prompt.endswith('?'):
                    raise ValueError('duplicate or malformed question')
                keys.add(key)
                target = ('No. ' if no else '') + (
                    f'“{x}” is a learned {op} written with conventional letters of the alphabet.')
                rows.append(dict(section=section, family=section+'-'+family, split=split,
                                 prompt=prompt, target=target, op="word", x=x, no=no))
    if len(rows) != 600:
        raise ValueError('unexpected count')
    return rows
