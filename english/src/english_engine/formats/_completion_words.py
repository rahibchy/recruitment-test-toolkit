"""Words for sentence completion, sorted by meaning.

Each group is one dimension of meaning with two opposite ends:
    name | what the dimension is about
    + word: meaning; ...
    - word: meaning; ...
"""
from __future__ import annotations

from dataclasses import dataclass

GROUPS = """
length | how many words are used
+ brief: using few words; short: not long; concise: giving information in few words; to the point: without unneeded words; succinct: expressed
  clearly in few words
- lengthy: very long; long: having many words or pages; wordy: using too many words; long-winded: using far more words than needed; verbose: using
  more words than needed

clarity | how easy it is to understand
+ clear: easy to understand; intelligible: able to be understood; unambiguous: having only one possible meaning; lucid: expressed in a very clear
  way; easy to follow: simple to understand
- confusing: hard to understand; unclear: not easy to understand; baffling: impossible to make sense of; obscure: hard to make out the meaning of;
  ambiguous: having more than one possible meaning; cryptic: having a hidden or puzzling meaning

cost | how much it costs
+ cheap: low in price; affordable: not costing too much; inexpensive: not costing much; reasonable: not too high in price
- expensive: costing a lot; costly: costing a lot of money; overpriced: costing more than it is worth; exorbitant: far too high in price;
  extortionate: unreasonably high in price

generosity | how willing someone is to give
+ generous: happy to give to others; giving: always ready to share; charitable: ready to help people in need; lavish: giving in large amounts
- stingy: unwilling to give or spend; selfish: thinking only of oneself; miserly: hating to part with money; parsimonious: extremely unwilling to
  spend money

thrift | how carefully money is spent
+ thrifty: careful not to waste money; frugal: spending as little as possible; sparing: using no more than is needed
- wasteful: using more than is needed; extravagant: spending far more than is reasonable; lavish: spending very freely; profligate: recklessly
  wasteful with money

diligence | how hard someone works
+ hard-working: putting a lot of effort into work; busy: having a lot to do; diligent: working with steady effort; industrious: working hard all the
  time; tireless: never stopping work
- lazy: unwilling to work; idle: doing no work

care | how much attention is paid to detail
+ careful: paying close attention; thorough: leaving nothing out; meticulous: very careful about small details; painstaking: taking great care over
  every detail
- careless: not paying enough attention; sloppy: done or working without care; negligent: failing to take proper care; slipshod: done or working
  without care

courage | how brave someone is
+ brave: ready to face danger; fearless: not afraid of anything; courageous: able to face danger or pain; intrepid: without fear of danger; bold:
  not afraid to act or speak
- cowardly: lacking any courage; scared: full of fear; timid: easily frightened; faint-hearted: lacking courage

sociability | how someone gets on with company
+ friendly: pleasant and easy to talk to; outgoing: enjoying meeting people; sociable: liking company; welcoming: greeting people warmly;
  gregarious: very fond of company
- shy: nervous about meeting people; unfriendly: cold towards others; withdrawn: keeping away from other people; unsociable: not enjoying company;
  aloof: keeping a cool distance from others

talk | how much someone talks
+ talkative: fond of talking; chatty: fond of friendly talk; loquacious: talking a great deal; garrulous: talking too much
- quiet: saying little; silent: not speaking; uncommunicative: unwilling to talk; taciturn: saying very little by nature; reticent: unwilling to say
  what one thinks

confidence | how highly someone thinks of themselves
+ modest: not boasting about oneself; humble: not thinking oneself better than others; unassuming: not wanting attention or praise; self-effacing:
  keeping oneself out of the light
- boastful: talking too proudly about oneself; big-headed: thinking too highly of oneself; conceited: far too proud of oneself; arrogant: behaving
  as if better than others

temper | how calm someone is
+ calm: not worried or excited; relaxed: free from worry; composed: in control of one's feelings; unruffled: not upset by events; imperturbable:
  impossible to upset; unflappable: staying calm in any crisis
- nervous: worried and tense; anxious: very worried; agitated: upset and unable to keep still; frantic: wild with worry

flexibility | how ready someone is to change
+ flexible: ready to change when needed; open-minded: willing to consider new ideas; adaptable: able to adjust to new conditions; accommodating:
  willing to fit in with others
- stubborn: refusing to change one's mind; inflexible: unwilling to change; obstinate: refusing to give way; intransigent: refusing any compromise

reliability | how far someone or something can be relied on
+ reliable: able to be trusted to do what is expected; dependable: always doing what is needed; steadfast: firm and unchanging in duty
- unreliable: not able to be depended on; undependable: likely to let others down; erratic: changing without any pattern; capricious: changing
  suddenly for no reason

honesty | how truthful someone is
+ honest: telling the truth; truthful: saying only what is true; sincere: meaning what one says; principled: acting on what is right
- dishonest: not telling the truth; untruthful: saying things that are not true; deceitful: hiding the truth to mislead others

candour | how directly someone speaks their mind
+ frank: saying openly what one thinks; candid: open and honest in speech; forthright: speaking directly without fear
- secretive: hiding what one knows; evasive: avoiding a direct answer; guarded: careful not to say too much

kindness | how someone treats the feelings of others
+ kind: caring about others; caring: looking after others; considerate: thinking of other people's needs; compassionate: feeling for those who
  suffer
- unkind: not caring about others; cruel: causing pain on purpose; heartless: having no pity; uncaring: not interested in other people's troubles;
  callous: not caring about the pain of others

conviction | how strongly it persuades
+ strong: hard to argue against; persuasive: able to make people agree; compelling: so strong that it must be believed; irrefutable: impossible to
  prove wrong
- weak: not convincing; unconvincing: failing to make people believe it; flimsy: too weak to be believed; tenuous: very weak and uncertain

decisiveness | how easily someone makes decisions
+ decisive: quick to make firm decisions; determined: having made a firm decision; resolute: firm in purpose; single-minded: fixed on one aim
- indecisive: unable to make decisions; irresolute: unable to settle on a course; hesitant: slow to decide

speed | how fast it is
+ fast: moving or happening quickly; quick: done in a short time; swift: happening with great speed; prompt: done without delay
- slow: taking a long time; unhurried: taking plenty of time; sluggish: moving or working slowly

permanence | how long it lasts
+ lasting: continuing for a long time; permanent: continuing for ever; enduring: lasting for many years; long-lived: continuing for a long time
- short-lived: lasting only a short time; temporary: lasting for a limited time; fleeting: over almost at once

commonness | how often it is found
+ common: found often; ordinary: not special or unusual; commonplace: seen everywhere; widespread: found in many places; frequent: happening often
- rare: not found often; uncommon: not often seen; unusual: different from what is normal; infrequent: not happening often

quantity | how much there is
+ plentiful: existing in large amounts; abundant: more than enough; generous: larger than usual; bountiful: given in large amounts
- limited: not great in amount; scarce: not enough for what is needed; meagre: too small in amount; paltry: so small as to be almost worthless

durability | how well it stands up to use
+ strong: not easily broken; sturdy: solidly made; tough: able to take hard use; robust: strong and unlikely to break; durable: lasting well in use
- weak: easily broken; fragile: easily broken or damaged; delicate: easily damaged; flimsy: thin and easily broken; brittle: hard but easily broken

safety | how likely it is to cause harm
+ safe: not likely to cause harm; harmless: unable to cause harm; risk-free: involving no danger
- dangerous: likely to cause harm; unsafe: not free from danger; hazardous: full of risk; treacherous: full of hidden dangers; perilous: full of
  danger; harmful: causing damage; slippery: hard to stand or walk on safely

novelty | how new the idea is
+ original: not copied from anything else; inventive: full of new ideas; innovative: introducing new ideas; groundbreaking: doing what has never
  been done; novel: new and unlike anything before
- unoriginal: copied from others; ordinary: not special in any way; conventional: following the usual way; predictable: just as anyone would guess;
  derivative: copied from the work of others

currency | how up to date it is
+ modern: using the latest ideas; up to date: including the latest information
- old-fashioned: belonging to an earlier time; outdated: no longer up to date; out of date: no longer correct for the present time

interest | how well it holds attention
+ interesting: holding one's attention; exciting: causing great interest; gripping: holding the attention completely; engaging: pleasantly
  interesting; enthralling: holding the attention completely; amusing: funny and entertaining
- boring: not interesting; dull: without interest; tedious: long and tiring; monotonous: never changing and so boring

importance | how much it matters
+ important: mattering a great deal; major: large in effect; significant: large enough to matter; far-reaching: having wide effects; momentous: of
  very great importance; considerable: large enough to matter
- minor: small and not serious; unimportant: not mattering much; trivial: too small to matter; insignificant: too small to matter; negligible: so
  small that it can be ignored; slight: very small

complexity | how many parts or steps it has
+ complicated: having many parts and hard to follow; complex: made of many connected parts; intricate: having many small, detailed parts
- simple: having few parts; straightforward: having no difficult parts

size | how big it is
+ huge: extremely large; large: bigger than usual; immense: extremely large; spacious: with plenty of room
- tiny: extremely small; small: not large; minute: extremely small; cramped: without enough space; compact: taking up little space

weight | how heavy it is
+ heavy: weighing a lot; bulky: large and awkward to carry
- light: weighing little; lightweight: weighing less than usual; easy to carry: not heavy

fairness | how fairly each side is treated
+ fair: treating everyone equally; impartial: not favouring either side; unbiased: free from favouritism; even-handed: treating both sides the same
- unfair: not treating everyone equally; one-sided: favouring only one side; biased: favouring one side; prejudiced: judging before knowing the
  facts; partisan: strongly supporting one side

skill | how well someone can do the job
+ skilled: having the ability to do something well; experienced: having done something many times; proficient: able to do something well;
  accomplished: showing great skill; competent: able to do the job properly; gifted: having natural ability; skilful: showing skill
- inexperienced: new to the work; unskilled: lacking training; incompetent: lacking the ability to do the job; amateurish: lacking the skill of a
  professional; inept: having no skill at all; clumsy: awkward and without skill

optimism | what someone expects of the future
+ hopeful: expecting good things; optimistic: expecting the best; positive: looking on the good side; sanguine: cheerfully confident about the
  future
- gloomy: expecting bad things; pessimistic: expecting the worst; despondent: very low in spirits and without hope

enthusiasm | how much someone wants to take part
+ eager: wanting very much to begin; enthusiastic: showing great interest; passionate: having very strong feelings for something; excited: looking
  forward to something very much
- uninterested: not wanting to know more; bored: no longer interested; indifferent: not caring either way; half-hearted: showing little effort or
  interest; apathetic: showing no interest at all

approval | how far it praises
+ positive: saying good things; complimentary: expressing praise; admiring: showing respect and praise; favourable: expressing a good opinion
- negative: saying bad things; critical: pointing out faults; hostile: strongly against something; scathing: criticising very harshly; disparaging:
  suggesting that something has little worth

severity | how hard the treatment is
+ harsh: hard and unkind; strict: not allowing any exception; stringent: very strict; draconian: extremely severe; punishing: so hard as to be
  exhausting
- mild: not severe; lenient: not as strict as expected

accuracy | how close it is to the truth
+ accurate: free from mistakes; correct: without mistakes; precise: exact in every detail
- inaccurate: not exactly right; incorrect: containing mistakes; flawed: spoiled by mistakes; faulty: not correct because of a mistake

stability | how much it changes
+ constant: never changing; settled: not likely to change
- changeable: likely to change; variable: often changing

crowding | how many people are there
+ crowded: full of people; packed: completely full of people; bustling: full of busy people; congested: blocked by too much traffic or too many
  people; overcrowded: holding far too many people
- empty: having no one in it; deserted: with no people in it; uninhabited: with nobody living there

dryness | how wet or dry it is
+ dry: without water
- wet: covered in water; damp: slightly wet; waterlogged: so full of water that it can take no more; flooded: covered with water; muddy: covered in
  wet earth

fertility | how well things grow there
+ fertile: good for growing plants; green: covered with plants; productive: yielding good crops; lush: thick with healthy plants
- infertile: unable to produce crops; barren: where nothing grows; unproductive: yielding no crops

tidiness | how neat it is
+ tidy: with everything in its place; neat: well arranged; orderly: well organised
- untidy: with nothing in its place; messy: dirty or in disorder; cluttered: full of things left lying about

noise | how much sound there is
+ noisy: making a lot of sound; loud: making a lot of sound; deafening: loud enough to hurt the ears
- quiet: making little sound; silent: without any sound

usefulness | how much good it does
+ useful: helping people to do something; helpful: giving help; beneficial: having a good effect; effective: producing the wanted result;
  successful: achieving what was wanted
- useless: not helping at all; pointless: having no purpose; futile: certain to achieve nothing; ineffective: not producing the wanted result;
  fruitless: producing no result

prudence | how someone deals with risk
+ sensible: showing good judgement; cautious: taking care to avoid risk; prudent: thinking ahead to avoid risk; wary: on guard against danger or
  tricks
- foolish: showing poor judgement; reckless: taking risks without thinking; rash: acting without thinking of the risk; impulsive: acting on a sudden
  wish; impetuous: acting quickly without thought; foolhardy: taking foolish risks

obligation | whether people have a choice
+ compulsory: that must be done; required: that must be done; mandatory: ordered by a rule; obligatory: that must be done by rule
- optional: left to one's own choice; voluntary: done by choice

secrecy | how many people are allowed to know
+ secret: not to be told to others; confidential: meant to be kept private; undisclosed: not made known
- public: known or open to everyone; publicised: made widely known; open to everyone: kept from nobody

intention | whether it was meant to happen
+ deliberate: done on purpose; calculated: carefully planned beforehand
- accidental: happening by chance; unplanned: not arranged beforehand; unintentional: not done on purpose

expectation | how far it could have been guessed
+ predictable: easy to guess beforehand; foreseeable: able to be guessed in advance; unsurprising: just as expected
- surprising: not what was expected; unexpected: not thought likely; unforeseen: not known about in advance

similarity | how alike they are
+ similar: almost the same; alike: the same in most ways; identical: exactly the same
- different: not the same; unalike: not like each other; dissimilar: not alike; contrasting: clearly different from each other; contradictory:
  saying opposite things

politeness | how much respect is shown
+ polite: having good manners; respectful: showing respect; courteous: polite and thoughtful
- rude: not polite; impolite: having bad manners; disrespectful: showing no respect; ill-mannered: behaving rudely; insolent: very rude;
  discourteous: showing bad manners

alertness | how awake someone is
+ alert: quick to notice things; watchful: keeping a close eye on things; attentive: listening or watching closely; vigilant: always watching for
  danger; wide awake: fully awake
- sleepy: ready to fall asleep; tired: needing rest; drowsy: almost asleep; inattentive: not watching or listening

trust | how readily someone believes others
+ trusting: ready to believe others; unsuspecting: not thinking that anything is wrong; gullible: too easily tricked; credulous: too ready to
  believe things
- suspicious: not trusting others; distrustful: unwilling to trust; sceptical: doubting what one is told; mistrustful: having no trust

warmth | how warm or cold it is
+ warm: pleasantly high in temperature; sunny: full of sunlight; sweltering: uncomfortably hot
- cold: low in temperature; chilly: unpleasantly cool

beauty | how pleasant it is to look at
+ attractive: pleasant to look at; beautiful: very pleasing to look at; picturesque: as pretty as a picture; elegant: graceful in style
- ugly: unpleasant to look at

popularity | how many people like it
+ popular: liked by many people
- unpopular: liked by few people

mood | what mood someone is in
+ cheerful: happy and in good spirits
- irritable: easily annoyed

patience | how well someone can wait
+ patient: able to wait without complaint
- impatient: unable to wait calmly

punctuality | whether someone is on time
+ punctual: always on time
- late: after the proper time

appeal | how pleasing it is
+ encouraging: giving hope of success
- disappointing: less good than was hoped

distance | how far away it is
+ remote: far from other places
- nearby: not far away
"""

# Dimensions close enough in meaning for a word of one to suit a clue about the other: they are never mixed in a blank.
NEAR_GROUPS = """
generosity thrift; generosity kindness; diligence care; care prudence; courage prudence; sociability talk
talk candour; candour honesty; reliability honesty; reliability care; reliability stability; fairness honesty
kindness politeness; sociability kindness; sociability politeness; temper courage; courage decisiveness; clarity complexity
clarity length; clarity accuracy; novelty interest; novelty currency; novelty commonness; quantity commonness
quantity size; permanence durability; permanence stability; intention expectation; conviction accuracy; trust prudence
trust optimism; optimism enthusiasm; usefulness importance; size weight; diligence enthusiasm; diligence alertness
alertness enthusiasm; courage sociability; courage alertness; fairness kindness; interest length; expectation commonness
diligence reliability; alertness temper; expectation novelty; size importance; flexibility decisiveness; severity kindness
crowding noise; flexibility fairness; confidence politeness; mood optimism; mood temper; mood politeness
mood sociability; patience temper; patience politeness; punctuality reliability; popularity approval; popularity sociability
popularity usefulness; appeal expectation; appeal optimism; beauty tidiness; distance crowding; appeal approval
"""


@dataclass(frozen=True)
class Word:
    text: str
    meaning: str
    group: str
    end: str       # "+" or "-"


def _read():
    words, about = {}, {}
    for block in GROUPS.strip().split("\n\n"):
        head, *lines = block.replace("\n  ", " ").splitlines()
        name, subject = head.split(" | ")
        about[name] = subject
        for line in lines:
            entries = (entry.split(": ") for entry in line[2:].split("; "))
            words[name + line[0]] = tuple(Word(text, meaning, name, line[0]) for text, meaning in entries)
    return words, about


WORDS, ABOUT = _read()      # "cost+" -> its words, "cost" -> what the dimension is about
NEAR = {frozenset(pair.split()) for line in NEAR_GROUPS.strip().splitlines() for pair in line.split("; ")}


def opposite(end: str) -> str:
    return end[:-1] + ("-" if end.endswith("+") else "+")
