"""Sentences with one or two blanks, each with the words that may fill them.

One frame an entry, with the parts separated by | and any further lines set in
    name of the situation | blank 1 | blank 2 (left out when there is one blank) | sentence
A blank is written
    right words ~ their opposites : words on other subjects
Any right word fits the clue, and none of the others does, though all would suit the thing described. With one blank the
other subjects come as pairs of opposites, "polite/rude": a question shows one whole pair, so that the answer and its
opposite are not the only two options that go together.
In a sentence
    @          is a blank
    <...>      is a clue: the first belongs to blank 1, the second to blank 2; a single clue serves both blanks
    {word}     is a signal word; {^word} turns the clue round, so that the answer goes against it
               ({1^word} and {2^word} say which blank, when there are two)
    [a|b|c]    is a free choice that changes nothing in the logic; %F and %M stand for a woman's and a man's name
"""
from __future__ import annotations

ONE_BLANK = {
    ("Contrast", "Easy", "people"): """
shy friend | outgoing,friendly ~ shy,unfriendly : patient/impatient, generous/selfish | {^Although} %F <hardly says a word to strangers>, she is @
    with her close friends.
calm guide | calm,relaxed ~ nervous,anxious : polite/rude, hard-working/lazy | Most of the new [guides|drivers|nurses] were <worried and tense on
    the first day>, {^but} %F was @ from start to finish.
two mechanics | stubborn,inflexible ~ flexible,open-minded : polite/rude, honest/dishonest | The older [mechanic|baker|gardener] is <always
    willing to try a new way of working>; the younger one, {^by contrast}, is @.
two cooks | careless,sloppy ~ careful,thorough : generous/selfish, polite/rude | The two cooks share a kitchen, but not their habits: one <wipes
    every surface twice>, {^while} the other is @.
two neighbours | stingy,selfish ~ generous,giving : talkative/quiet, honest/dishonest | %M <gives away half of what he earns>, {^but} his
    neighbour is @.
two sisters | lazy,idle ~ hard-working,busy : modest/boastful, polite/rude | One sister <gets up at five to study and does not stop until dark>;
    the other, {^however}, is @.
""",
    ("Contrast", "Easy", "things"): """
new instructions | clear,easy to follow ~ confusing,unclear : interesting/boring, modern/old-fashioned | {^Although} the first set of instructions
    <left everyone puzzled>, the new set is @.
new bridge | strong,sturdy ~ weak,fragile : attractive/ugly, expensive/cheap | The old [bridge|gate|ladder] was <so rotten that nobody dared to
    use it>, {^but} the new one is @.
evening market | empty,deserted ~ crowded,packed : tidy/untidy, warm/cold | At noon the market square is <so full that it is hard to walk across>;
    by evening, {^however}, it is @.
river path | dry ~ wet,muddy : quiet/noisy, crowded/deserted | The lower path is <under water every spring>, {^but} the upper path stays @ all
    year.
tool prices | cheap,affordable ~ expensive,costly : modern/old-fashioned, strong/fragile | {^Unlike} the other shops in the street, <where even a
    hammer costs a day's wages>, this one sells tools that are @.
second lecture | interesting,exciting ~ boring,dull : accurate/inaccurate, positive/negative | The first talk <sent half of the hall to sleep>;
    the second, {^on the other hand}, was @.
""",
    ("Cause and effect", "Easy", "people"): """
icy road | cautious,sensible ~ reckless,foolish : polite/rude, friendly/unfriendly | {Because} the radio <had warned of ice on every road>, %F was
    @ behind the wheel.
long night | sleepy,tired ~ alert,wide awake : honest/dishonest, modest/boastful | %M <had not slept for two nights>, {so} he was @ all through
    the meeting.
winning team | hopeful,optimistic ~ gloomy,pessimistic : polite/rude, honest/dishonest | The players <had won every match of the season>, {so}
    they were @ when they talked about the final.
first week | inexperienced,unskilled ~ skilled,experienced : friendly/unfriendly, polite/rude | {Since} the new clerk <had never done this kind of
    work before>, he was plainly @.
same joke | bored,uninterested ~ eager,excited : kind/unkind, honest/dishonest | The guide <had heard the same joke four times a day for ten
    years>, {so} she was @ when a visitor began to tell it.
broken promises | suspicious,distrustful ~ trusting,unsuspecting : talkative/quiet, generous/stingy | The [builder|plumber|painter] <had broken
    three promises already>, {so} %F was @ when he made a fourth.
""",
    ("Cause and effect", "Easy", "things"): """
dry fields | dry ~ wet,muddy : noisy/quiet, safe/dangerous | <No rain had fallen for five months>, {so} the fields around the village were @.
single map | rare,unusual ~ common,ordinary : clear/confusing, useful/useless | {Because} <only four copies of the map were ever printed>, it is
    extremely @ today.
umbrella sale | cheap,affordable ~ expensive,costly : strong/fragile, attractive/ugly | The shop <cut its prices to almost nothing>, {so} for one
    week its [umbrellas|raincoats|boots] were @.
scrubbed hall | tidy,neat ~ untidy,messy : crowded/empty, warm/cold | <Six people had spent two days cleaning the hall>, {so} it was @ when the
    guests arrived.
cracked chair | weak,fragile ~ strong,sturdy : heavy/light, large/small | {Because} <two of its legs were badly cracked>, the chair was too @ to
    sit on.
drums upstairs | noisy,loud ~ quiet,silent : warm/cold, tidy/untidy | {Since} <three drummers practise on the floor above>, the reading room is @
    in the afternoons.
""",
    ("Definition", "Easy", "people"): """
checking twice | careful,thorough ~ careless,sloppy : friendly/unfriendly, polite/rude | The new [accountant|tailor|pharmacist] is @: <she checks
    every piece of work three times before she lets it go>.
giving neighbour | generous,giving ~ stingy,selfish : honest/dishonest, calm/nervous | %M is @; {in other words}, <he shares whatever he has with
    anyone who asks>.
fixed opinion | stubborn,inflexible ~ flexible,open-minded : polite/rude, honest/dishonest | The director is @; {that is}, <she never changes her
    mind, whatever the facts say>.
expecting the worst | pessimistic,gloomy ~ optimistic,hopeful : polite/rude, modest/boastful | %F was @ about the result; {in short}, <she was
    sure that everything would go wrong>.
night guard | reliable,dependable ~ unreliable,undependable : friendly/unfriendly, brave/cowardly | The night guard is @, {meaning that} <he
    always arrives on time and always does what he has promised>.
plain truth | honest,truthful ~ dishonest,untruthful : generous/selfish, calm/nervous | %M is @: <he has never told a lie, even when a lie would
    have saved him money>.
""",
    ("Definition", "Easy", "things"): """
thin manual | short,brief ~ long,lengthy : modern/outdated, accurate/inaccurate | The manual is @: <it says everything that it needs to say on two
    small pages>.
open choice | optional,voluntary ~ compulsory,required : popular/unpopular, cheap/expensive | The [talk|workshop|tour] is @; {in other words},
    <people may come or stay away as they like>.
skin cream | temporary,short-lived ~ permanent,lasting : harmless/dangerous, surprising/predictable | The effect of the cream is @; {that is}, <it
    wears off within the hour>.
deep cave | silent,quiet ~ noisy,loud : warm/cold, dry/damp | The cave is @, {meaning that} <not even the faintest sound can be heard there>.
two keys | alike,similar ~ different,unalike : heavy/light, modern/old-fashioned | The two [keys|coins|buttons] are @: <only an expert can tell
    one from the other>.
closed file | secret,confidential ~ public,open to everyone : accurate/inaccurate, long/short | The report is @; {in other words}, <nobody outside
    this room may know what it says>.
""",
    ("Example", "Easy", "people"): """
river rescue | brave,fearless ~ cowardly,timid : honest/dishonest, modest/boastful | %F is @: {for example}, <she once faced an angry bull to let
    two children escape>.
front desk | rude,impolite ~ polite,respectful : hard-working/lazy, calm/nervous | The new receptionist can be @. {For instance}, <he shouted at
    one visitor and laughed at the name of another>.
long story | talkative,chatty ~ quiet,silent : honest/dishonest, hard-working/lazy | %M is @; last week, {for example}, <he spoke for two hours
    without stopping>.
early start | hard-working,busy ~ lazy,idle : honest/dishonest, friendly/unfriendly | The caretaker is @: {for example}, <he starts at five every
    morning and never rests before the last job is done>.
saving string | thrifty,frugal ~ wasteful,extravagant : friendly/unfriendly, calm/nervous | My uncle is @. {To give one example}, <he washes and
    reuses sandwich bags so as not to buy new ones>.
own praise | boastful,big-headed ~ modest,humble : hard-working/lazy, calm/nervous | %F can be @: at dinner, {for instance}, <she told everyone
    that no one in the firm was as clever as she was>.
""",
    ("Example", "Easy", "things"): """
high windows | dangerous,unsafe ~ safe,harmless : interesting/boring, noisy/quiet | Some jobs in the city are @: {for example}, <cleaning windows
    forty floors up has injured a dozen workers>.
odd spoon | rare,unusual ~ common,ordinary : modern/old-fashioned, strong/fragile | The museum owns some @ objects, {such as} <a spoon of which
    only two others exist>.
extra button | useless,pointless ~ useful,helpful : attractive/ugly, expensive/cheap | The new phone has several @ features, {such as} <a button
    that does nothing at all>.
moved bus stop | important,major ~ minor,unimportant : harmless/dangerous, temporary/permanent | Tiny changes can have @ effects; {for example},
    <moving one bus stop doubled the number of passengers>.
saturday street | crowded,packed ~ empty,deserted : safe/dangerous, tidy/untidy | Parts of the old town are @ on Saturdays; {for instance},
    <people wait ten minutes just to enter the main street>.
long numbers | inaccurate,incorrect ~ accurate,correct : long/short, interesting/boring | Some of the labels are @; {for example}, <one gives the
    wrong year and another the wrong country>.
""",
    ("Continuation", "Easy", "people"): """
fearless crew | brave,fearless ~ cowardly,scared : honest/dishonest, hard-working/lazy | The captain <was not afraid of anything>, {and} her crew
    were {just as} @.
warm guests | friendly,welcoming ~ unfriendly,shy : modest/boastful, hard-working/lazy | The host <chatted warmly with every newcomer>, {and} his
    wife was {equally} @.
two clerks | dishonest,untruthful ~ honest,truthful : friendly/unfriendly, hard-working/lazy | One of the clerks <told lies whenever it suited
    him>, {and} the other was {just as} @.
business partners | hard-working,busy ~ lazy,idle : honest/dishonest, modest/boastful | %F <is at her desk twelve hours a day>, {and} her business
    partner is {just as} @.
rude speaker | rude,impolite ~ polite,respectful : calm/nervous, hard-working/lazy | The speaker <insulted the audience twice>, {and} his
    assistant was {equally} @.
nervous pair | nervous,anxious ~ calm,relaxed : polite/rude, modest/boastful | The bride <could not stop her hands from shaking>, {and} the groom
    was {just as} @.
""",
    ("Continuation", "Easy", "things"): """
second film | boring,dull ~ interesting,exciting : modern/old-fashioned, expensive/cheap | The first film was <so slow and empty that people fell
    asleep>, {and} the second was {just as} @.
two rooms | untidy,messy ~ tidy,neat : warm/cold, large/small | The bedroom floor was <covered in old clothes and newspapers>, {and} the kitchen
    was {equally} @.
old tent | strong,tough ~ weak,fragile : heavy/light, expensive/cheap | The tent <has come through nine winters without a tear>, {and} its poles
    are {just as} @.
wrong figures | inaccurate,incorrect ~ accurate,correct : secret/public, long/short | The first set of figures <did not match the records>, {and}
    the second set was {equally} @.
loud corridor | noisy,loud ~ quiet,silent : warm/cold, tidy/untidy | The hall <shook with shouting and music>, {and} the corridor outside was
    {just as} @.
clear map | clear,easy to follow ~ confusing,unclear : large/small, modern/outdated | The guidebook is <so well explained that a child could use
    it>, {and} the map that comes with it is {just as} @.
""",
    ("Degree", "Easy", "people"): """
asleep standing | tired,sleepy ~ alert,wide awake : friendly/unfriendly, polite/rude | By the end of his shift %M was {so} @ {that} <he almost
    dozed off standing up>.
shaking pen | nervous,anxious ~ calm,relaxed : careful/careless, polite/rude | %F was {so} @ before the interview {that} <she could not hold her
    pen still>.
hiding child | shy ~ friendly,outgoing : generous/selfish, careful/careless | The little boy was {so} @ {that} <he hid behind his father whenever
    a visitor said hello>.
blind bend | reckless,foolish ~ cautious,sensible : talkative/quiet, honest/dishonest | The driver was {so} @ {that} <he overtook three lorries on
    a blind bend>.
no compromise | stubborn,inflexible ~ flexible,open-minded : polite/rude, honest/dishonest | The chairman was {so} @ {that} <no argument, however
    good, could make him think again>.
borrowed coat | generous,giving ~ selfish,stingy : modest/boastful, calm/nervous | %F is {so} @ {that} <she once gave her only coat to a
    stranger>.
""",
    ("Degree", "Easy", "things"): """
great stadium | large,huge ~ small,tiny : modern/old-fashioned, noisy/quiet | The [stadium|harbour|warehouse] is {so} @ {that} <it takes half an
    hour to walk from one end to the other>.
one finger | light,easy to carry ~ heavy,bulky : strong/fragile, expensive/cheap | The box was {so} @ {that} <a child could lift it with one
    finger>.
lost engineers | confusing,unclear ~ clear,easy to follow : interesting/boring, important/unimportant | The instructions were {so} @ {that} <even
    the engineers could not work out what to do>.
again and again | exciting,interesting ~ boring,dull : noisy/quiet, modern/old-fashioned | The ride was {so} @ {that} <children begged to go on it
    again and again>.
old computer | slow ~ fast,quick : noisy/quiet, heavy/light | The old computer was {so} @ {that} <it needed ten minutes to open one file>.
wet floor | wet,flooded ~ dry : large/small, warm/cold | After the storm the cellar was {so} @ {that} <the boxes on the floor began to float>.
""",
    ("Contrast", "Medium", "single"): """
leather chairs | extravagant,wasteful ~ thrifty,frugal : decisive/indecisive, unassuming/conceited | {For all} his talk of saving money, the new
    manager proved @, <ordering leather chairs for rooms that nobody used>.
fire alarm | composed,unruffled ~ agitated,frantic : courteous/ill-mannered, sociable/withdrawn | {^Far from} being <shaken by the alarm>, %F
    remained @ and finished her sentence before leading everyone outside.
august beach | overcrowded,packed ~ deserted,empty : hazardous/safe, chilly/sweltering | The brochure promises a peaceful retreat, {but} in August
    the beach is @, <with hardly room to put down a towel>.
new building | original,innovative ~ unoriginal,conventional : elegant/ugly, complex/simple | Critics <had expected a copy of the architect's
    earlier work>; {^instead}, the design of the new library turned out to be @.
second witness | evasive,guarded ~ frank,candid : courteous/ill-mannered, attentive/drowsy | {^While} the first witness <gave a plain answer to
    every question>, the second was @.
short storm | lasting,enduring ~ short-lived,fleeting : foreseeable/unforeseen, deliberate/accidental | The storm was over in minutes; its effect
    on the harbour, {though}, was @, for <the damage can still be seen twenty years later>.
free advice | sceptical,suspicious ~ trusting,gullible : courteous/ill-mannered, talkative/uncommunicative | {^Whereas} his colleagues <believed
    every word of the salesman's story>, %M was @ from the start.
""",
    ("Cause and effect", "Medium", "single"): """
two surveys | dissimilar,contrasting ~ similar,identical : positive/negative, surprising/unsurprising | {Because} the two surveys <asked different
    questions of different people>, their results were bound to be @.
third offer | wary,cautious ~ rash,reckless : courteous/ill-mannered, generous/miserly | The board <had been cheated twice by the same supplier>,
    {and so} its members were @ when a third offer arrived.
worn-out valley | barren,infertile ~ fertile,productive : noisy/quiet, hazardous/safe | Years of overuse <had robbed the soil of everything that
    crops need>, {leaving} the valley @.
wrong year | flawed,inaccurate ~ accurate,precise : concise/lengthy, optimistic/pessimistic | {Since} the clerk <had copied his figures from the
    wrong year>, the forecast was @.
closed valve | futile,ineffective ~ effective,successful : costly/inexpensive, deliberate/accidental | The valve <had been fitted upside down>,
    {with the result that} every attempt to pump out the water was @.
first voyage | clumsy,amateurish ~ skilful,accomplished : secret/public, costly/inexpensive | {As} <no one on board had ever sailed before>, their
    first attempt to leave the harbour was @.
melting ice | hazardous,dangerous ~ safe,risk-free : noisy/quiet, picturesque/ugly | {Because} <the ice on the lake had begun to crack>, the short
    cut across it was now @.
""",
    ("Definition", "Medium", "single"): """
fair chair | impartial,even-handed ~ biased,prejudiced : courteous/ill-mannered, diligent/idle | As a chairperson %F is @; {that is to say}, <she
    lets neither friendship nor dislike affect a ruling>.
two readings | ambiguous ~ unambiguous,clear : fair/one-sided, up to date/outdated | One clause of the contract is @: <it can be read in two quite
    different ways>.
spreading beetle | common,widespread ~ rare,uncommon : harmless/dangerous, noisy/silent | The beetle is now @ in the region; {in other words},
    <there is one under almost every stone>.
private meeting | secret,undisclosed ~ public,publicised : brief/lengthy, gripping/tedious | The meeting was @; {put simply}, <nobody outside the
    room was to learn that it had taken place>.
act first | impulsive,rash ~ cautious,prudent : sociable/withdrawn, generous/miserly | %M is @ by nature: <he acts first and thinks about the
    dangers afterwards>.
old friendship | enduring,long-lived ~ short-lived,fleeting : surprising/predictable, useful/pointless | The friendship between the two villages
    has been @, {in the sense that} <it has outlasted every quarrel for three centuries>.
no way back | determined,single-minded ~ indecisive,hesitant : sociable/withdrawn, optimistic/pessimistic | Once %F has chosen a goal she is @:
    <nothing will turn her aside from it>.
""",
    ("Example", "Medium", "single"): """
floor tiles | meticulous,painstaking ~ slipshod,careless : modern/old-fashioned, courteous/ill-mannered | The inspector's @ approach is well
    known; she once, {for instance}, <spent a whole day measuring the gaps between floor tiles>.
refused evidence | obstinate,stubborn ~ adaptable,open-minded : courteous/ill-mannered, talkative/uncommunicative | %F can be @: when the figures
    proved her wrong, {for example}, <she simply repeated her first opinion>.
dry pond | pointless,useless ~ useful,effective : strict/lenient, clear/confusing | Several of the park's rules are @; one, {for example}, <bans
    fishing in a pond that dried up long ago>.
april weather | changeable,variable ~ settled,constant : warm/chilly, dry/wet | Weather in the hills is @; on a single day in April, {for
    example}, <walkers met sunshine, hail, fog and snow in turn>.
covered shifts | considerate,caring ~ unkind,uncaring : frank/evasive, talkative/uncommunicative | The staff are @ in their dealings with one
    another; {for instance}, <they take over the shifts of anyone whose child is ill>.
leaking jug | fragile,flimsy ~ sturdy,robust : modern/old-fashioned, heavy/lightweight | Many of the stall's goods are @: one jug, {for example},
    <broke apart the first time it was filled>.
two samples | surprising,unexpected ~ predictable,unsurprising : positive/negative, secret/public | Some of the test results were @; {for
    instance}, <the cheapest glue beat all the others, which nobody in the laboratory could explain>.
""",
    ("Continuation", "Medium", "single"): """
padded chapters | long-winded,wordy ~ concise,to the point : original/unoriginal, accurate/inaccurate | The first chapter <could be cut by half
    without losing a single idea>, {and} the second is {no less} @.
cave guide | composed,unruffled ~ agitated,nervous : skilled/inexperienced, courteous/ill-mannered | The guide <did not even blink when the lights
    went out in the cave>, {and} her young assistant was {similarly} @.
old website | outdated,out of date ~ up to date,modern : concise/wordy, engaging/tedious | The museum's website <still lists prices from ten years
    ago>; its printed guide is {likewise} @.
match officials | biased,unfair ~ impartial,unbiased : calm/nervous, courteous/ill-mannered | {Not only} <did the referee cheer for one of the
    teams>; the timekeeper, {too}, was @.
building site | noisy,loud ~ quiet,silent : heavy/lightweight, expensive/inexpensive | The drill <could be heard three streets away>, {and} the
    generator was {equally} @.
second route | hazardous,treacherous ~ safe,risk-free : crowded/deserted, warm/cold | The north slope of the mountain <has claimed several
    climbers>, {and} the southern slope is {hardly less} @.
two reviews | complimentary,favourable ~ critical,hostile : lengthy/brief, accurate/inaccurate | The first review <called the exhibition a
    triumph>, {and} the second was {every bit as} @.
""",
    ("Degree", "Medium", "single"): """
missed trains | gripping,engaging ~ tedious,dull : accurate/inaccurate, up to date/outdated | The talk was {so} @ {that} <several listeners forgot
    that they had trains to catch>.
finest scale | slight,insignificant ~ considerable,significant : surprising/predictable, constant/variable | The difference in weight between the
    samples was {so} @ {that} <only the finest scale in the building could detect it>.
clockwork | intricate,complex ~ simple,straightforward : heavy/lightweight, noisy/quiet | The clock's machinery is {so} @ {that} <a specialist
    needs a month to put its four hundred parts back together>.
caption | meticulous,careful ~ careless,negligent : generous/miserly, courteous/ill-mannered | The editor was {so} @ {that} <he measured the space
    between the lines with a ruler>.
cup of rice | scarce,limited ~ plentiful,abundant : heavy/lightweight, safe/unsafe | Supplies on the island were {so} @ {that} <each family
    received a single cup of rice a day>.
meeting date | indecisive,hesitant ~ decisive,determined : honest/deceitful, modest/arrogant | The committee was {too} @ {to} <choose even a date
    for its next meeting>.
site helmet | strict,stringent ~ lenient : popular/unpopular, modern/outdated | The rule about helmets is {so} @ {that} <nobody may step onto the
    site without one, even for a minute>.
""",
}

TWO_BLANKS = {
    ("Contrast", "Medium", "pair"): """
handouts | brief,short ~ lengthy,long : inaccurate,modern | lengthy,long ~ brief,short : outdated,accurate | {Although} the lecturer's handouts
    were @, <filling no more than half a page>, her talks were @ and <regularly ran an hour over time>.
two lifts | slow,sluggish ~ fast,quick : unsafe,cramped | noisy,loud ~ quiet,silent : expensive,modern | The old lift is @, <taking four minutes
    to climb three floors>, {whereas} the new one is {so} @ {that} <it wakes the whole building>.
two shores | crowded,packed ~ deserted,empty : sunny,tidy | deserted,empty ~ crowded,packed : chilly,muddy | {While} the north shore is @, <with
    long queues at every café>, the south shore is {so} @ {that} <you can walk all day without meeting anyone>.
own shoes | thrifty,frugal ~ extravagant,wasteful : honest,anxious | generous,charitable ~ stingy,miserly : polite,suspicious | %F is @ with her
    own money, <mending shoes that others would throw away>, {but} @ towards people in need, <to whom she gives a tenth of her pay>.
two engineers | stubborn,inflexible ~ flexible,open-minded : talkative,skilled | indecisive,hesitant ~ decisive,determined : dishonest,polite |
    The first engineer was @ and <would not hear of any change to the drawings>; the second, {by contrast}, was {so} @ {that} <he could not even
    choose a colour for the door>.
two tests | similar,identical ~ contrasting,dissimilar : surprising,disappointing | different,contrasting ~ identical,similar :
    predictable,encouraging | In the laboratory the two paints gave @ results, <with no gap between them that anyone could measure>; outdoors,
    {however}, their results were @, <since one lasted a year and the other a week>.
""",
    ("Cause and effect", "Medium", "pair"): """
glass sensor | fragile,delicate ~ sturdy,robust : expensive,heavy | cautious,sensible ~ reckless,foolish : enthusiastic,friendly | {Because} the
    sensor is @ and <breaks if it is so much as tapped>, the technicians have become @, <moving it only on a bed of foam>.
wrong order | incorrect,flawed ~ accurate,correct : lengthy,old-fashioned | experienced,skilled ~ inexperienced,unskilled : impatient,lazy | The
    instructions were @, <with two steps printed in the wrong order>, {so} even @ builders, <with decades of work behind them>, made mistakes.
gold paint | expensive,costly ~ cheap,inexpensive : dangerous,modern | sparing,thrifty ~ wasteful,extravagant : enthusiastic,careless | The paint
    was @, <costing more than the furniture itself>, {so} the artist was @ with it, <using a single drop at a time>.
auditor's doubts | similar,alike ~ different,contradictory : lengthy,confidential | short-lived,temporary ~ lasting,permanent :
    undisclosed,trivial | {Since} the two reports were @, <agreeing on every figure>, the auditor's doubts were @ and <had gone by lunchtime>.
supply talks | suspicious,sceptical ~ trusting,gullible : generous,tired | fruitless,futile ~ successful,effective : secret,brief | The buyer had
    become @, <refusing to believe a word that the supplier said>, {so} the talks were @: <after nine meetings nothing had been agreed>.
icy bridge | treacherous,dangerous ~ safe,risk-free : quiet,deserted | cautious,sensible ~ reckless,foolish : impatient,polite | The bridge is @
    in winter, <when black ice covers it>, {so} local drivers are @ and <cross it at walking pace>.
""",
    ("Definition", "Medium", "pair"): """
free and plain | optional,voluntary ~ compulsory,mandatory : secret,popular | clear,unambiguous ~ confusing,ambiguous : one-sided,outdated | The
    agreement is @, {that is}, <each side may choose whether to follow it>; it is also @, <leaving nobody in doubt about what it says>.
empty island | barren,infertile ~ fertile,green : beautiful,small | uninhabited,deserted ~ overcrowded,bustling : dangerous,cold | The island is
    @, {meaning that} <nothing will grow there>, and it is also @: <no one has set foot on it for years>.
station clock | accurate,precise ~ inaccurate,faulty : modern,expensive | heavy,bulky ~ light,easy to carry : fragile,noisy | The station clock is
    both @, {meaning that} <it is never more than a second out>, and @, {meaning that} <four people are needed to lift it>.
fair and calm | fair,impartial ~ unfair,biased : skilled,talkative | calm,composed ~ nervous,agitated : modest,frugal | As a teacher %M was @,
    {that is}, <he treated every pupil alike>, and @, {which is to say} <he never once raised his voice or lost control>.
careful giver | careful,meticulous ~ careless,sloppy : friendly,punctual | generous,charitable ~ selfish,stingy : brave,talkative | The librarian
    is @, {in that} <she checks every label twice>, and @, {in that} <she gives half her salary to the village school>.
old and rare | old-fashioned,outdated ~ modern,up to date : bulky,expensive | rare,uncommon ~ common,ordinary : fragile,cheap | The camera is @,
    {in other words}, <it belongs to a time before colour film>, and it is also @: <only three like it are known>.
""",
    ("Example", "Medium", "pair"): """
small flat | small,cramped ~ large,spacious : damp,modern | noisy,loud ~ quiet,silent : untidy,cold | The flat is @ and @: {for example}, <two
    people cannot stand in the kitchen at once>, and <the neighbours' radio can be heard through every wall>.
monday and tuesday | kind,considerate ~ unkind,cruel : nervous,talkative | rude,ill-mannered ~ polite,courteous : drowsy,honest | The guard was @
    one day and @ the next: {for example}, <he comforted a lost child on Monday> and <swore at a visitor on Tuesday>.
coin and stamp | rare,uncommon ~ common,ordinary : heavy,durable | tiny,minute ~ huge,large : modern,delicate | Some of the exhibits are @, {such
    as} <a coin of which only one other survives>, while others are @, {such as} <a book no bigger than a grain of rice>.
easy but slow | simple,straightforward ~ complicated,complex : inexpensive,modern | slow,sluggish ~ fast,quick : noisy,unsafe | The machine is @
    but @: {for example}, <a beginner needs to learn only two buttons>, but <it takes an hour to print a page>.
two brothers | generous,giving ~ selfish,stingy : talkative,skilled | honest,truthful ~ dishonest,deceitful : hard-working,optimistic | The
    brothers differ: [Omar|Diego|Kwame] is @, {as} when <he gave a stranger his last coins>, and [Bilal|Tomasz|Arjun] is @, {as} when <he reported
    his own mistake although nobody had noticed it>.
two gardeners | hard-working,tireless ~ lazy,idle : modest,friendly | brave,courageous ~ cowardly,timid : thrifty,cheerful | The two gardeners are
    known for different reasons. One is @: {for instance}, <she once dug from dawn to midnight>. The other is @: {for instance}, <she climbed a
    burning tree to save a cat>.
""",
    ("Continuation", "Medium", "pair"): """
attic | untidy,cluttered ~ tidy,orderly : noisy,spacious | damp,wet ~ dry : cold,empty | The attic was @ and, {what is more}, @: <papers lay
    scattered over every surface>, and <water dripped from the beams>.
new tram | fast,quick ~ slow,sluggish : silent,spacious | cheap,inexpensive ~ expensive,costly : safe,modern | The new tram is @, <covering the
    route in half the time>; {moreover}, it is @, <with a fare lower than the price of a newspaper>.
clinic staff | experienced,skilled ~ inexperienced,unskilled : talkative,tired | friendly,welcoming ~ unfriendly,withdrawn : hard-working,honest |
    The clinic's nurses are @, <with twenty years of practice each>, {and} its receptionists are @, <greeting every patient with a smile>.
bad witness | dishonest,untruthful ~ honest,truthful : brave,nervous | confusing,unclear ~ clear,intelligible : one-sided,confidential | The
    witness was @, <inventing a name and an address>, {and} his written statement was @ {as well}: <no one could work out what it meant>.
borrowed plot | unoriginal,predictable ~ original,inventive : gloomy,popular | long-winded,wordy ~ concise,to the point : inaccurate,outdated |
    Her first novel was @, <with a plot taken from a dozen others>; {in addition}, it was @, <with twenty pages on the weather alone>.
noisy tools | noisy,loud ~ quiet,silent : bulky,modern | dangerous,unsafe ~ safe,harmless : slow,expensive | The saw is @, <so that the operator
    must wear ear protection>; it is {also} @, <having injured three people this year>.
""",
    ("Degree", "Medium", "pair"): """
dropped box | heavy,bulky ~ light,easy to carry : expensive,old-fashioned | fragile,flimsy ~ sturdy,robust : cheap,noisy | The box was {so} @
    {that} <three men could hardly lift it>, and {so} @ {that} <it split open when they set it down>.
village and city | deserted,empty ~ crowded,bustling : chilly,tidy | crowded,congested ~ deserted,empty : modern,untidy | The village became {so}
    @ {that} <its shops closed for lack of customers>, {while} the city became {so} @ {that} <people waited an hour to board a train>.
dull and dear | dull,tedious ~ exciting,gripping : modern,accurate | expensive,overpriced ~ cheap,affordable : common,small | The play was {so} @
    {that} <half the audience fell asleep>, and the tickets were {so} @ {that} <they swallowed a week's wages>.
two detectives | careful,thorough ~ careless,sloppy : talkative,unfriendly | lazy,idle ~ hard-working,diligent : generous,honest | One detective
    was {so} @ {that} <she opened every drawer twice>, {but} her partner was {so} @ {that} <he spent the whole morning in a deckchair>.
child's recipe | simple,straightforward ~ complicated,intricate : cheap,safe | original,innovative ~ unoriginal,conventional : quick,expensive |
    The recipe is {so} @ {that} <a child of six can follow it>, {yet} {so} @ {that} <no cook had ever thought of anything like it>.
two climbers | timid,scared ~ brave,courageous : honest,polite | reckless,foolish ~ cautious,sensible : dishonest,unfriendly | The older climber
    was {too} @ {to} <go near the edge even with a rope>, {while} the younger was {so} @ {that} <he hung over it by one hand for a photograph>.
""",
    ("Contrast", "Hard", "people"): """
professor at home | loquacious,talkative ~ taciturn,uncommunicative : conceited,punctual | reticent,taciturn ~ talkative,garrulous :
    irritable,stingy | The professor who was so @ in the lecture hall, <answering every question for ten minutes>, was @ at home, {where} <a nod
    was the most that his family could expect>.
captain and officer | composed,unflappable ~ frantic,agitated : experienced,courteous | agitated,frantic ~ composed,unruffled :
    inexperienced,discourteous | {1^Unlike} the captain, who had remained @, the first officer was @ throughout the storm, <screaming orders and
    then begging the crew to forget them>.
treasurer | extravagant,profligate ~ frugal,thrifty : talkative,secretive | extravagant,profligate ~ frugal,thrifty : pessimistic,obstinate |
    {1^Though} the members believed the treasurer to be @ with the club's money, <he had never spent a coin without a receipt>; it was his deputy
    who had been @, <billing the club for a yacht>.
violinist and teacher | modest,unassuming ~ arrogant,conceited : cheerful,industrious | modest,self-effacing ~ boastful,conceited :
    gifted,impatient | {1^Hardly} anyone would call the violinist @, for <she tells every interviewer that she has no equal>. Her teacher,
    {however}, is {so} @ {that} <he gives his pupils the credit for his own prizes>.
two negotiators | obstinate,intransigent ~ accommodating,flexible : courteous,talkative | intransigent,obstinate ~ accommodating,flexible :
    pessimistic,evasive | The newspapers had called her @, {1^yet} <she gave way on four of the five points>; it was the other side that proved @,
    <refusing to alter so much as a comma>.
guest and host | gregarious,sociable ~ withdrawn,unsociable : generous,modest | gregarious,sociable ~ aloof,withdrawn : extravagant,punctual |
    {1^However} @ the invitation had made him sound, the host <left his own party to read in the cellar>; it was the oldest guest who proved @,
    <and had learned every name in the room by midnight>.
""",
    ("Contrast", "Hard", "things"): """
sequel | innovative,groundbreaking ~ predictable,derivative : lengthy,harmless | derivative,unoriginal ~ original,inventive :
    inaccurate,long-winded | {1^Far from} being the @ work that the posters had promised, the sequel was @: <every scene in it could be found in
    the earlier film>.
costly cure | short-lived,fleeting ~ lasting,enduring : harmless,costly | exorbitant,extortionate ~ affordable,reasonable :
    surprising,confidential | The relief that the treatment brings is {1^anything but} @: <patients are still free of pain ten years later>. Its
    price, {however}, is @, <far beyond the means of most families>.
monday's evidence | compelling,persuasive ~ flimsy,unconvincing : confidential,trivial | flimsy,unconvincing ~ compelling,persuasive :
    confidential,significant | The evidence that had seemed @ on Monday, <when no one could find a gap in it>, looked @ by Friday, <when a single
    laboratory test left it in ruins>.
desert and shore | barren,infertile ~ fertile,lush : remote,chilly | barren,infertile ~ fertile,lush : noisy,overcrowded | The plateau is {1^not
    as} @ {as} it looks, for <three hundred kinds of flower grow among its rocks>. The shore below, {for all} its beauty, is @: <no seed has ever
    taken root there>.
quiet opening | deserted,empty ~ overcrowded,packed : chilly,untidy | congested,overcrowded ~ deserted,empty : slippery,picturesque | The curator
    had feared that the gallery would be @; {1^instead}, <queues had formed before dawn>, and even the side streets were @, <blocked by coaches
    from morning to night>.
two contracts | lucid,intelligible ~ baffling,obscure : courteous,outdated | baffling,cryptic ~ lucid,intelligible : generous,modern | The
    lawyer's letter was {1^by no means} @: <three colleagues read it and reached three conclusions>. The tenant's reply, {strangely enough}, was
    even more @, <being a list of numbers that nobody could explain>.
""",
    ("Cause and effect", "Hard", "people"): """
false alarms | sceptical,mistrustful ~ trusting,credulous : modest,sociable | slow,unhurried ~ swift,prompt : dishonest,ill-mannered | {Because}
    <there had been three false alarms that week>, the wardens were @ about the fourth; and {since} this one was real, it mattered a great deal
    that they were @, <finishing their tea before they stood up>.
mocked apprentice | talkative,loquacious ~ taciturn,reticent : clumsy,punctual | reticent,taciturn ~ talkative,loquacious : careless,wasteful |
    The apprentice had {1^once} been @, but <he was mocked each time he opened his mouth>, {and so} it is no wonder that he grew @.
careful heirs | generous,charitable ~ miserly,parsimonious : timid,agitated | parsimonious,miserly ~ generous,charitable : sociable,ill-mannered |
    Their father had been so @ that <he gave away land, paintings and finally the house>; his children, who {2^blamed their poverty on it}, grew
    up to be @ themselves.
surgeon | accomplished,proficient ~ incompetent,inept : talkative,modest | optimistic,sanguine ~ pessimistic,despondent : thrifty,talkative |
    {Since} the surgeon was known to be @, <having completed two thousand operations without a single failure>, the family were @: <they had
    already booked a holiday for the spring>.
new foreman | negligent,slipshod ~ meticulous,painstaking : arrogant,sociable | meticulous,painstaking ~ negligent,slipshod :
    courageous,optimistic | The last foreman had been dismissed for being @, <leaving bolts loose and forms unsigned>, and the owners were
    determined that his replacement, {2^unlike him}, should be @.
switched guards | vigilant,watchful ~ drowsy,inattentive : courteous,modest | drowsy,inattentive ~ vigilant,watchful : miserly,talkative |
    {1^Nobody could call} the night watchman @, {since} <he had snored as the thieves walked past him>; the owners {therefore} refused to hire
    anyone else who seemed @.
""",
    ("Cause and effect", "Hard", "things"): """
salted soil | barren,unproductive ~ fertile,productive : remote,overcrowded | meagre,paltry ~ abundant,bountiful : costly,dangerous | The land had
    been @ ever {since} <sea water covered it and killed every root>, {so} nobody was surprised that the first harvest, <which did not fill a
    single cart>, was @.
two courts | unambiguous,lucid ~ ambiguous,obscure : outdated,one-sided | contrasting,contradictory ~ similar,identical : confidential,favourable
    | {Because} the wording of the rule was {1^less} @ than its authors had supposed, <allowing at least three readings>, two judges reached @
    conclusions, <one in favour of the club and one against it>.
new alloy | robust,durable ~ brittle,fragile : heavy,inexpensive | widespread,commonplace ~ rare,uncommon : confidential,expensive | The metal is
    @, <surviving blows that shatter steel>, {and} its use has {therefore} become @: <hardly a workshop is without it>.
long rehearsal | accidental,unplanned ~ deliberate,calculated : dangerous,costly | unforeseen,unexpected ~ foreseeable,predictable :
    useful,lasting | {Because} <every step had been rehearsed for months>, {1^nothing} in the launch was @; the power cut at the end was {thus}
    all the more @, <since not one of the planners had imagined it>.
two inks | lasting,enduring ~ short-lived,temporary : amusing,harmless | permanent,enduring ~ fleeting,temporary : dull,surprising | {Since} <the
    ink faded within a week>, the message on the wall was {1^less} @ than its author had hoped; the sculptor's mark, {though}, <had been cut deep
    into the stone> and was {therefore} @.
severe rules | lenient,mild ~ stringent,draconian : modern,original | infrequent,rare ~ common,widespread : unintentional,trivial | {1^Few} people
    would call the penalties @, {since} <a single late arrival costs a month's pay>; it is perhaps for this reason that lateness is @, <the record
    showing two cases in thirty years>.
""",
    ("Definition", "Hard", "people"): """
critic | impartial,unbiased ~ partisan,prejudiced : timid,extravagant | partisan,biased ~ impartial,even-handed : idle,talkative | To call the
    critic @ is no insult: <he owes nothing to either side and has no favourites>. The editor who hired him, {however}, is @, {meaning that} <she
    prints only what helps her friends>.
brother and sister | dependable,steadfast ~ unreliable,erratic : talkative,pessimistic | erratic,capricious ~ dependable,steadfast :
    timid,charitable | She was as @ as her brother was @: {that is}, <she gave what she had promised, when she had promised it, for forty years>,
    {whereas} <no one could guess from one hour to the next what he would want>.
energetic clerk | idle,lazy ~ industrious,diligent : dishonest,timid | incompetent,inept ~ competent,proficient : boastful,miserly | The trouble
    with the clerk was {1^not} that he was @ but that he was @; {that is}, <he worked longer hours than anyone else in the office>, but <he had no
    idea how the work should be done>.
founder's coat | frugal,thrifty ~ extravagant,wasteful : unsociable,optimistic | imperturbable,unflappable ~ agitated,frantic :
    garrulous,pessimistic | The founder was @, {by which} her pupils meant that <she owned one coat and wanted no second>, and @, {by which} they
    meant that <no insult or disaster could disturb her>.
two advisers | candid,forthright ~ evasive,guarded : generous,optimistic | timid,faint-hearted ~ courageous,bold : lazy,arrogant | An adviser who
    is truly @ <tells clients exactly what they do not want to hear>; one who is @ <sees the danger but is too frightened to mention it>.
two hosts | generous,lavish ~ stingy,miserly : cautious,industrious | courteous,respectful ~ disrespectful,insolent : careless,talkative | A host
    may be @ {2^without} being @: {that is}, <he may fill every plate three times over> and still <insult his guests with every word>.
""",
    ("Definition", "Hard", "things"): """
harmless remedy | harmless,safe ~ dangerous,hazardous : costly,old-fashioned | useless,ineffective ~ beneficial,effective : novel,affordable | The
    remedy is as @ as it is @, {which is to say that} <it has never hurt anybody>, {and that} <it has never cured anybody either>.
plain style | lucid,intelligible ~ obscure,baffling : old-fashioned,one-sided | gripping,enthralling ~ tedious,monotonous : inaccurate,even-handed
    | The style of the book is @: <each sentence can be understood at first reading>. It is {2^far from} @, {though}, for <few readers have the
    patience to reach the second chapter>.
weak link | compelling,persuasive ~ flimsy,tenuous : confidential,significant | irrefutable,compelling ~ flimsy,unconvincing :
    confidential,surprising | The link between the two events is {1^less} @ {than} the author claims: <one new fact would be enough to break it>.
    Her case against the earlier theory, {however}, is @; <nobody has yet found an answer to it>.
rare metal | scarce,limited ~ plentiful,abundant : expensive,dangerous | widespread,commonplace ~ rare,uncommon : harmful,secret | Supplies of the
    metal are @: <all the known mines together would not fill a lorry>. Its uses, {nevertheless}, are @, {in that} <there is no home or factory
    without them>.
two dialects | similar,alike ~ dissimilar,unalike : complicated,old-fashioned | similar,alike ~ dissimilar,different : elegant,complicated | The
    two dialects are {1^less} @ {than} visitors suppose, {in that} <they share neither words nor sounds>; the two scripts, {on the other hand},
    are @, {since} <a reader of one can read the other at sight>.
two-part course | voluntary,optional ~ compulsory,mandatory : costly,popular | optional,voluntary ~ obligatory,mandatory : tedious,confidential |
    The first part of the course is {1^no longer} @, {since} <students have lost the right to skip it>; the second is still @, {that is},
    <students may take it or leave it>.
""",
    ("Example", "Hard", "people"): """
explorer | intrepid,courageous ~ timid,cowardly : honest,industrious | boastful,conceited ~ modest,self-effacing : thrifty,drowsy | The explorer
    was {1^by no means} @: {for example}, <he turned back whenever he heard thunder>. In print, {though}, he was @, <describing each short walk as
    the greatest journey of the age>.
registrar | accommodating,flexible ~ inflexible,obstinate : talkative,timid | courteous,respectful ~ discourteous,insolent : lazy,pessimistic |
    The registrar was {1^less than} @: {for example}, <she refused a form because its ink was the wrong shade of blue>. She was, {though}, always
    @, <and once wrote a letter of apology for yawning>.
gambler and accountant | reckless,impetuous ~ prudent,cautious : dishonest,unsociable | cautious,prudent ~ reckless,impulsive :
    discourteous,optimistic | %F is @: {for example}, <she once bet the company's savings on the toss of a coin>. Her accountant, <who keeps an
    umbrella in every room in case the roof leaks>, is if anything too @.
judge and nephew | impartial,even-handed ~ biased,partisan : talkative,pessimistic | heartless,callous ~ compassionate,considerate : idle,timid |
    The judge was @ in court, {as} when <she fined her own nephew exactly as she would a stranger>, but she was {2^never} @: {for example}, <she
    sat beside him every night that he was in hospital>.
twins | honest,principled ~ deceitful,dishonest : idle,pessimistic | deceitful,dishonest ~ honest,principled : uncommunicative,courageous | The
    twins are alike only in looks: Farid is @, {as} when <he handed back a wallet with every note still in it>, {whereas} Faisal is @, {as} when
    <he sold the same bicycle to three different buyers>.
two readers | gullible,credulous ~ sceptical,suspicious : industrious,discourteous | suspicious,sceptical ~ gullible,trusting : generous,thrifty |
    %F is @: {for instance}, <she sent money to a stranger who claimed to be a king>. Her brother errs the other way: he is {so} @ {that}, {for
    example}, <he telephones the bank to ask whether its letters are real>.
""",
    ("Example", "Hard", "things"): """
town rules | clear,intelligible ~ confusing,baffling : modern,original | harsh,draconian ~ lenient,mild : secret,voluntary | The town's by-laws
    are {1^far from} @; one, {for example}, <contradicts itself twice in a single line>. The penalties, {such as} <a month in prison for dropping
    a glove>, are @.
finds | rare,unusual ~ common,ordinary : heavy,cheap | significant,momentous ~ trivial,insignificant : confidential,inaccurate | {1^Not all} of
    the finds are @: one, {for example}, is <a bottle top of a kind made by the million>. A few, {such as} <a letter that changes the whole
    history of the town>, are @.
planned surprises | unplanned,accidental ~ deliberate,calculated : costly,trivial | accidental,unplanned ~ deliberate,calculated : secret,useful |
    Some of the festival's surprises were {1^not} really @: <the 'sudden' street party, {for example}, had been in the diary for a year>. Others
    were indeed @, {such as} <the parade that got lost because a map was upside down>.
big manual | simple,straightforward ~ complicated,intricate : expensive,heavy | considerable,significant ~ slight,negligible : secret,lasting |
    The gadget is {1^hardly} @: {for example}, <its manual has forty pages on the 'on' switch alone>. {2^Nor} are its benefits @; {for instance},
    <it saves the owner four seconds a week>.
side effects | short-lived,fleeting ~ lasting,permanent : rare,harmless | permanent,lasting ~ short-lived,temporary : common,predictable | Some
    side effects are @, {such as} <a tickle that is gone before the patient can mention it>; others, {such as} <a loss of hearing that no
    treatment can reverse>, are @.
muddy valley | dry ~ wet,waterlogged : quiet,chilly | safe,risk-free ~ hazardous,dangerous : bustling,noisy | The valley is {1^rarely} @; {for
    instance}, <in most months the paths are ankle-deep in mud>. {2^Nor} is it @: <a sudden landslide, {for example}, swallowed a tractor last
    spring>.
""",
    ("Continuation", "Hard", "people"): """
silent table | taciturn,uncommunicative ~ talkative,garrulous : courageous,optimistic | reticent,uncommunicative ~ talkative,loquacious :
    generous,timid | The guests were {no less} @ than their host, <who had not uttered a word since the soup>; the waiters, {too}, were @,
    <answering every question with a shrug>.
credit thief | disrespectful,insolent ~ courteous,respectful : idle,charitable | deceitful,dishonest ~ honest,sincere : industrious,optimistic |
    {Not content with} being @, <mocking her staff in front of customers>, the manager was {also} @, <claiming to have done work that she had
    never even seen>.
trainer | enthusiastic,passionate ~ indifferent,half-hearted : dishonest,extravagant | eager,enthusiastic ~ apathetic,indifferent :
    ill-mannered,cautious | The trainer was @, <cheering each step that a beginner took>, {and} the beginners soon became @ {themselves}, <begging
    for extra sessions before breakfast>.
father and mother | timid,faint-hearted ~ courageous,intrepid : thrifty,talkative | optimistic,sanguine ~ pessimistic,despondent :
    impulsive,ill-mannered | {Like} his father, <who hid in the cellar at the first sound of thunder>, %M was @; {like} his mother, <who was
    certain that every cloud would pass>, he was {also} @.
old and new firm | deceitful,dishonest ~ honest,principled : sociable,talkative | honest,principled ~ deceitful,dishonest : courageous,cheerful |
    The old partners had been @, <cheating friend and rival alike>, {and} the new ones were {2^no more} @, <using the same false scales>.
two stewards | idle,lazy ~ industrious,diligent : timid,honest | diligent,industrious ~ idle,lazy : generous,talkative | The first steward was @,
    <spending his shifts asleep behind the curtain>, {and} the second was {2^scarcely more} @, <since he left every task for somebody else>.
""",
    ("Continuation", "Hard", "things"): """
two passes | treacherous,perilous ~ safe,risk-free : overcrowded,picturesque | safe,risk-free ~ perilous,treacherous : muddy,quiet | The first
    pass was @, <strewn with loose rock above a sheer drop>, {and} the second was {2^no more} @, <since avalanches swept across it daily>.
long preface | long-winded,verbose ~ concise,succinct : accurate,modern | concise,succinct ~ long-winded,verbose : original,one-sided | The
    preface is @, <taking ten pages to say what needs one>, {and} the chapters that follow are {2^no more} @, <with footnotes that run on longer
    than the text>.
bad reviews | hostile,scathing ~ favourable,admiring : lengthy,confidential | critical,disparaging ~ favourable,complimentary : outdated,original
    | The early reviews were @, <comparing the singer to a broken gate>, {and} those that followed were {equally} @, <advising readers to save
    their money>.
two floors | damp,wet ~ dry : noisy,overcrowded | tidy,orderly ~ cluttered,untidy : quiet,spacious | The lower floors are @, <with puddles on the
    stairs and mould on the walls>, {and} the upper ones are {2^hardly} @, <since nobody has swept or sorted anything there for ten years>.
planned theft | accidental,unintentional ~ deliberate,calculated : trivial,widespread | deliberate,calculated ~ accidental,unintentional :
    trivial,fruitless | What had {1^at first sight} been taken for @ damage was {in fact} @: <every broken window had been marked on a plan a week
    before>.
two theories | flimsy,unconvincing ~ compelling,persuasive : confidential,hostile | persuasive,compelling ~ flimsy,unconvincing :
    confidential,original | The first explanation was @, <collapsing at the first question>, {and} the one that replaced it was {2^scarcely more}
    @: <even its author soon gave it up>.
""",
    ("Degree", "Hard", "people"): """
gorge guide | courageous,intrepid ~ timid,cowardly : talkative,extravagant | reckless,foolhardy ~ prudent,cautious : ill-mannered,lazy | The guide
    was {so} @ {that} <he had crossed the gorge alone by night>, but he was {2^not so} @ {as} to forget the danger to others: <beginners never
    crossed it without ropes>.
baker and son | extravagant,profligate ~ frugal,thrifty : unsociable,lazy | frugal,thrifty ~ extravagant,wasteful : uncommunicative,discourteous |
    The baker's son was {every bit as} @ {as} the old man had been @: <he burned banknotes to light the oven>, {whereas} <his father had made one
    match last a week>.
missing comma | meticulous,painstaking ~ negligent,slipshod : generous,cheerful | timid,faint-hearted ~ courageous,bold : lazy,miserly | The clerk
    was {sufficiently} @ {to} <notice one missing comma in a thousand pages>, {but} {far too} @ {to} <mention it to the chairman, whose temper
    terrified him>.
wavering referee | impartial,even-handed ~ biased,partisan : optimistic,talkative | indecisive,irresolute ~ decisive,resolute :
    industrious,miserly | The referee was {so} @ {that} <even the losing team never accused him of favouritism>, {yet} {so} @ {that} <he changed
    each ruling twice before the game could go on>.
sleeper and sister | vigilant,watchful ~ drowsy,inattentive : modest,courteous | watchful,vigilant ~ drowsy,inattentive : miserly,pessimistic | %M
    was {1^not half so} @ {as} his sister: <he slept through the fire alarm>, {while} she was {so} @ {that} <the click of a distant lock would
    bring her to the window>.
proud chef | conceited,arrogant ~ modest,unassuming : thrifty,timid | generous,charitable ~ stingy,miserly : inattentive,indecisive | The chef was
    {so} @ {that} <he named eleven dishes after himself>, {yet} {so} @ {that} <no hungry stranger ever left his door without a free meal>.
""",
    ("Degree", "Hard", "things"): """
gearbox | intricate,complex ~ simple,straightforward : quiet,lightweight | durable,robust ~ fragile,flimsy : inexpensive,outdated | The gearbox is
    {so} @ {that} <its plans fill a small library>, {yet} {so} @ {that} <it has run for sixty years without a single repair>.
crack in the dam | tiny,minute ~ huge,immense : common,harmless | far-reaching,momentous ~ trivial,insignificant : predictable,temporary | The
    crack in the dam was {so} @ {that} <engineers needed a lens to see it>, {but} its effects were {so} @ {that} <the whole valley had to be
    rebuilt>.
dull lecture | monotonous,tedious ~ enthralling,gripping : accurate,even-handed | lengthy,long-winded ~ brief,concise : inaccurate,critical | The
    lecture was {so} @ {that} <the speaker's own assistant dozed off>, though it could {2^not} be called @: <it ended twenty minutes before anyone
    expected>.
rental terms | harsh,punishing ~ lenient,mild : original,effective | baffling,obscure ~ lucid,unambiguous : outdated,public | The tenants found
    the terms {1^less} @ {than} @: <a month's delay cost them nothing but a polite reminder>, {but} <not one tenant in ten could say what the
    terms meant>.
desert air | rare,infrequent ~ common,frequent : heavy,harmful | dry ~ damp,wet : noisy,cold | Rain there is {so} @ {that} <some children have
    grown up without seeing it>, {and} the wind is {so} @ {that} <a soaked shirt loses every drop in minutes>.
loud machine | noisy,deafening ~ quiet,silent : old-fashioned,compact | useful,effective ~ useless,ineffective : modern,bulky | The machine is
    {so} @ {that} <it can be heard across the bay>, and yet {2^hardly} anyone who owns one would call it @, since <it has never once worked>.
""",
}
