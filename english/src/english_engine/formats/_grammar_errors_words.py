"""More sentences for error identification: idiom, word choice, adjectives and adverbs, sentence structure, conditionals.

Each frame: name, slots, sentence, anchor (words outside the underlining that prove the mistake), rule.
"""
from __future__ import annotations

from ._grammar import Group

IDIOM = (
    Group("idiom", "Easy", "Everyday words that take one fixed preposition", (
        ("marine biology", {"name": "Amir|Clara|Ngozi", "what": "marine biology|local history|computer music"},
         "{name} is interested [!in=>on//for] {what} and [hopes|`Hopes` agrees with the singular subject.] [to study|`Hope` is followed by `to` "
         "and the plain verb.] it [at|`At` is a correct preposition with `college`.] college [after|`After` shows which event comes first.] "
         "[finishing|After the preposition `after`, the -ing form is right.] school.",
         "is interested", "The adjective `interested` is followed by `in`."),
        ("match and weather", {"what": "match|picnic|boat race", "a": "windy|wet|unpredictable"},
         "[Whether|`Whether` introduces a question with two possible answers.] the {what} [goes|`Goes` agrees with the singular noun before it.] "
         "ahead depends [!on=>of//from] the weather, [which|`Which` refers to a thing.] [has been|`Has been` goes with a period up to now.] {a} "
         "[all|`All week` needs no preposition.] week.",
         "depends", "The verb `depend` is followed by `on`."),
        ("loud crowd", {"what": "announcement|speaker|guide", "place": "station|square|market"},
         "The passengers were listening [!to=>at//on] the {what}, but the noise [of|`The noise of` something is the correct combination.] the "
         "crowd [in|`In` is a correct preposition here.] the {place} [made|`Made` stays in the past tense like the rest.] [it|`It` prepares for "
         "`to hear`, which comes later.] impossible [to hear|`Impossible` is followed by `to` and the plain verb.] anything.",
         "were listening", "The verb `listen` is followed by `to`."),
        ("last bus", {"who": "family|visitors|musicians", "what": "bus|train|ferry"},
         "The {who} [finally|`Finally` is an adverb and can stand before the verb.] arrived [!at=>to] the station [just|`Just as` means `at the "
         "very moment when`.] as the last {what} [was|`Was` agrees with the singular noun before it.] [leaving|`Leaving` completes the past "
         "continuous.] [for|`Leave for` a place is the correct combination.] the coast.",
         "arrived", "The verb `arrive` is followed by `at` or `in`, never by `to`, because it names a place reached and not a direction."),
        ("tool kit", {"what": "kit|set|collection", "n": "five|six|eight"},
         "The {what} consists [!of=>from//in] {n} tools, [each of|`Each of` picks out the members of a group one by one.] [which|After a "
         "preposition, `which` is used for things.] [has|`Has` agrees with the singular `each`.] [its|`Its` refers to the singular `each`.] own "
         "[place|The singular is right because each tool has one.] in the box.",
         "consists", "The verb `consist` is followed by `of`."),
        ("fear of heights", {"who": "adults|climbers|actors", "what": "flying|heights|deep water"},
         "[Many|`Many` goes with a plural noun.] {who} are afraid [!of=>from] {what}, [even though|`Even though` introduces a strong contrast.] "
         "they [know|`Know` agrees with the plural `they`.] [that|`That` introduces what is known.] the danger [is|`Is` agrees with the singular "
         "noun `danger`.] small.",
         "are afraid", "The adjective `afraid` is followed by `of`."),
    )),
    Group("idiom", "Medium", "Verbs and adjectives with a fixed preposition or verb form", (
        ("noise rules", {"who": "factory|nightclub|airport", "what": "noise|waste|lighting"},
         "[From|`From` marks the starting point.] next year, the {who} must comply [!with=>to] the new {what} rules or [pay|`Pay` matches "
         "`comply` after `must`.] a fine [of|`A fine of` an amount is the correct combination.] [up to|`Up to` names the highest possible "
         "amount.] [several|`Several` goes with a plural noun.] thousand dollars.",
         "comply", "The verb `comply` is followed by `with`."),
        ("snow at the depot", {"what": "snow|fog", "who": "commuters|nurses|students"},
         "The heavy {what} prevented the buses [!from leaving=>to leave] the depot, [so|`So` introduces the result.] [many|`Many` goes with a "
         "plural noun.] {who} [had to|`Had to` is the past of `must`.] [walk|`Had to` is followed by the plain form `walk`.] to work [that|`That "
         "morning` points to a time in the past.] morning.",
         "prevented", "`Prevent` someone is followed by `from` and the -ing form: `from leaving`."),
        ("acting head", {"name": "Hana|Emeka|Lucas", "what": "department|laboratory|kitchen"},
         "{name} is capable [!of running=>to run] the {what}, [having|`Having` with a past participle shows an earlier action.] [done|`Done` is "
         "the past participle needed after `having`.] so [twice|`Twice` is the correct word for `two times`.] [while|`While` introduces the time "
         "during which something was true.] the director [was|`Was` agrees with the singular noun `director`.] away.",
         "is capable", "The adjective `capable` is followed by `of` and the -ing form: `of running`."),
        ("park plan", {"who": "residents|shopkeepers|parents", "what": "park|playground|footpath"},
         "The {who} object [!to=>at//against] the plan [because|`Because` introduces the reason.] it [would remove|`Would` is followed by the "
         "plain form `remove`.] the [only|`Only` stands before the noun it limits.] {what} [within|`Within walking distance` is a fixed phrase.] "
         "walking distance [of|`Within walking distance of` a place is the correct combination.] the school.",
         "object", "The verb `object` is followed by `to`."),
        ("paying for the meal", {"who": "guests|visitors|musicians", "what": "meal|taxi|broken glass"},
         "The {who} insisted [!on paying=>to pay] for the {what}, [although|`Although` introduces a contrast.] the [host|`Host` is the correct "
         "word for a person who receives guests.] [had|`Had` with a past participle places this before another past event.] [already|`Already` "
         "can stand between the parts of the verb.] [offered|`Offered` is the past participle needed after `had`.] to do so.",
         "insisted", "The verb `insist` is followed by `on` and the -ing form: `on paying`."),
        ("vehicle rules", {"what": "vehicles|scooters|boats", "how": "electricity|gas|solar power"},
         "The new rules apply [!to=>on] [all|`All` can stand directly before a plural noun.] {what}, [including|`Including` introduces a part of "
         "the group.] [those|`Those` stands for the plural `{what}`.] [that|`That` correctly introduces a clause about things.] [run|`Run` "
         "agrees with the plural `those`.] on {how}.",
         "rules apply", "When `apply` means `be in force for`, it is followed by `to`."),
    )),
    Group("idiom", "Hard", "Fixed combinations split by other words", (
        ("scheme's success", {"what": "scheme|exhibition|repair project", "who": "staff|volunteers"},
         "The success of the {what} [has|`Has` agrees with the singular noun `success`.] [largely|`Largely` is an adverb and can stand between "
         "the parts of the verb.] been attributed, in several reports, [!to=>for//with] the patience [of|`The patience of` people is the correct "
         "combination.] the {who} [who|`Who` refers to people.] [ran|`Ran` is the simple past of `run`.] it.",
         "been attributed", "The verb `attribute` links a result `to` its cause, even when other words come between them."),
        ("critics' choice", {"what,who": "novel/author|film/director|opera/composer"},
         "[Most|`Most` can stand directly before a plural noun.] critics [now|`Now` fits the present tense.] regard the {who}'s last {what}, "
         "[which|`Which` refers to a thing.] [was|`Was` agrees with the singular noun before `which`.] ignored at first, [!as=>like//for] a "
         "masterpiece [of|`A masterpiece of` its kind is the correct combination.] [its|`Its` refers to the singular `{what}`.] kind.",
         "regard", "The verb `regard` is completed by `as`: people regard something as a masterpiece."),
        ("distracted director", {"who": "director|editor|head teacher", "what": "budget|building work|coming inspection"},
         "The {who} was so preoccupied that week [!with=>on//of] the {what} that nobody [dared|`Dared` stays in the past tense like the rest.] "
         "[to mention|`Dare` can be followed by `to` and the plain verb.] [how|`How` introduces an indirect question.] [unhappy|`Unhappy` is an "
         "adjective after `were`.] the assistants [were|`Were` stays in the past tense like the rest.].",
         "preoccupied", "The adjective `preoccupied` is followed by `with`, even when a time phrase comes between them."),
        ("nurses on bicycles", {"who": "nurses|students|porters", "place": "hospital|college|station"},
         "[Most of|`Most of the` is a correct phrase.] the {who} [who|`Who` refers to people.] [live|`Live` agrees with the plural noun before "
         "`who`.] [near|`Near` is a preposition and needs no `to`.] the {place} prefer cycling through the park [!to=>than] driving, "
         "[even|`Even` stands before the words it stresses.] [in|`In` is used with kinds of weather.] heavy rain.",
         "prefer cycling", "The verb `prefer` sets one thing against another with `to`, not `than`."),
        ("two trials", {"what": "trial|survey|experiment", "who": "patients|volunteers|households"},
         "The results of the second {what} were not consistent [!with=>to//of] [those|`Those` stands for the plural `results`.] of the first, "
         "[which|`Which` refers to a thing.] [had|`Had` with a past participle places this before the second {what}.] [involved|`Involved` is "
         "the past participle needed after `had`.] [far|`Far` can strengthen a comparative.] fewer {who}.",
         "consistent", "The adjective `consistent` is followed by `with` when two things agree."),
        ("credited discovery", {"name": "Professor Lindqvist|Dr Adeyemi|Dr Castellanos", "what": "comet|moss|cave"},
         "{name} is [usually|`Usually` stands after the verb `is`.] credited, at least in this country, [!with=>of] having discovered the "
         "{what}, [although|`Although` introduces a contrast.] two [amateurs|The plural is right after `two`.] [had|`Had` with a past participle "
         "places this before another past event.] [described|`Described` takes a direct object.] it [earlier|`Earlier` is the correct "
         "comparative of `early`.].",
         "credited", "A person is credited `with` an achievement: `credited with having discovered`."),
    )),
)

WORDS = (
    Group("words", "Easy", "Common pairs of words that are often confused", (
        ("quiet shop", {"who": "customers|cyclists|tourists", "what": "shop|cafe|market"},
         "There were [!fewer=>less] {who} [in|`In` is the usual preposition here.] the {what} today [than|`Than` follows a comparative.] "
         "[yesterday|`Yesterday` is an adverb and needs no preposition.], [so|`So` introduces the result.] we closed [early|`Early` is an adverb "
         "here and never takes -ly.].",
         "{who}", "`Fewer` is used with things that can be counted, such as `{who}`; `less` is used with amounts."),
        ("strike and trains", {"what": "strike|roadworks|storm", "who": "local trains|night buses|ferry times"},
         "The {what} will not [!affect=>effect] {who}, [but|`But` introduces the contrast.] passengers [should|`Should` is followed by the plain "
         "verb.] [check|`Should` is followed by the plain form `check`.] the timetable [before|`Before` shows which event comes second.] they "
         "[travel|`Travel` agrees with the plural `they`.].",
         "will not", "`Affect` is the verb meaning `influence`; `effect` is normally the noun for a result."),
        ("bags in the hall", {"who": "students|players|singers", "what": "bags|coats|instruments"},
         "The {who} left [!their=>there//they're] {what} in the hall [while|`While` introduces the time during which something was happening.] "
         "they [were|`Were` agrees with the plural `they`.] [having|`Having` completes the past continuous.] lunch, [and|`And` joins two events "
         "in order.] [nobody|`Nobody` already contains the negative, so `moved` needs none.] moved them.",
         "{what} in the hall", "The possessive is `their`; `there` refers to a place and `they're` means `they are`."),
        ("pharmacist's advice", {"who,what": "pharmacist/medicine|vet/cream|gardener/plant food"},
         "The {who} gave us [some|`Some` goes with a noun that cannot be counted.] useful [!advice=>advise] [about|`About` introduces the "
         "subject.] the {what} and [told|`Told` matches the past tense of `gave`.] [us|`Tell` needs the person as its object.] [when|`When` "
         "introduces an indirect question about time.] to use it.",
         "useful", "The noun is `advice`; `advise` is the verb."),
        ("lost ticket", {"what": "ticket|receipt|locker key"},
         "Please keep your {what} [safe|`Safe` is an adjective describing the thing kept.], [because|`Because` introduces the reason.] if you "
         "[!lose=>loose] it, you [will|`Will` fits a future result.] [have|`Will` is followed by the plain form `have`.] [to pay|`Have` is "
         "followed by `to` and the plain verb when it means `must`.] for a new one.",
         "it, you", "The verb is `lose`; `loose` is an adjective meaning `not tight`."),
        ("borrowed ladder", {"what": "ladder|drill|wheelbarrow", "job": "clean the gutters|mend the shed|tidy the garden"},
         "May I [!borrow=>lend] your {what} [for|`For` is used with a length of time.] an hour? I [want|`Want` agrees with `I`.] [to|`Want` is "
         "followed by `to` and the plain verb.] {job} [before|`Before` shows which event comes second.] it [rains|After `before`, the present is "
         "used for a future event.].",
         "your {what}", "The person who receives something `borrows` it; the owner `lends` it."),
    )),
    Group("words", "Medium", "Pairs of similar words that need the sentence to be understood", (
        ("reason for delay", {"what": "delay|price rise|closure", "of": "steel|timber|skilled workers"},
         "The [!principal=>principle] reason [for|`Reason for` something is the correct combination.] the {what} [was|`Was` agrees with the "
         "singular noun `reason`.] a shortage [of|`A shortage of` something is the correct combination.] {of}, [as|`As` introduces the reason "
         "here.] the report [clearly|`Clearly` is an adverb describing `shows`.] shows.",
         "reason", "The adjective meaning `main` is `principal`; a `principle` is a rule or belief."),
        ("rent in April", {"who": "landlord|owner|company", "month": "April|September"},
         "The {who} has decided to [!raise=>rise] the rent [in|`In` is used with months.] {month}, [although|`Although` introduces a contrast.] "
         "[few|`Few` goes with the plural noun `tenants`.] tenants [can|`Can` is followed by the plain verb.] [afford|`Can` is followed by the "
         "plain form `afford`.] to pay more.",
         "the rent", "`Raise` takes an object, here `the rent`; `rise` never does."),
        ("lost letters", {"what": "letters|parcels|suitcases", "place": "depot|sorting office|storeroom"},
         "A large [!number=>amount] of {what} were damaged [when|`When` introduces the time of the event.] the {place} [flooded|`Flooded` is the "
         "simple past for a finished event.], and [most|`Most of them` is a correct phrase.] of them [have|`Have` agrees with the plural `most "
         "of them`.] [still|`Still` can stand before `not`.] not been replaced.",
         "of {what}", "`Number` is used with things that can be counted, such as `{what}`; `amount` is used with substances and qualities."),
        ("sauce for the fish", {"what": "sauce|salad|side dish", "with": "fish|lamb|mushrooms"},
         "The chef [chose|`Chose` is the simple past of `choose`.] a {what} that would [!complement=>compliment] the {with} [without|`Without` "
         "is followed by the -ing form.] [hiding|After `without`, the -ing form is needed.] [its|`Its` is the possessive form, without an "
         "apostrophe.] taste [too|`Too much` is a correct phrase.] much.",
         "the {with}", "To `complement` something is to go well with it; to `compliment` is to praise."),
        ("returned goods", {"what": "returned goods|used batteries|old phones", "who": "shop|warehouse"},
         "The {who} will [!accept=>except] {what} [only|`Only` stands before the condition it limits.] if they [are|`Are` agrees with the plural "
         "`they`.] [brought|`Brought` is the past participle of `bring`, needed for the passive.] [in|`Bring in` is a correct combination.] "
         "[before|`Before` is used for the latest possible time.] noon.",
         "{what}", "To `accept` is to take what is offered; `except` means `but not`."),
        ("sleeping dog", {"what": "dog|cat|fox", "where": "in the sun|on the doorstep|under the bench"},
         "The {what} has been [!lying=>laying] {where} [since|`Since` marks the starting point and goes with the present perfect.] noon, "
         "[although|`Although` introduces a contrast.] it [usually|`Usually` is an adverb of frequency and stands before the verb.] "
         "[sleeps|`Sleeps` agrees with `it`.] [indoors|`Indoors` is an adverb and needs no preposition.].",
         "{where}", "`Lie` means `rest` and takes no object, so its -ing form `lying` is right; `lay` means `put down` and needs an object."),
    )),
    Group("words", "Hard", "Words of similar form that a quick reader takes for one another", (
        ("two prizes", {"a": "Aiko|Beatriz|Samuel", "b": "Marek|Leila|Oluwaseun", "for": "months|years"},
         "The first and second prizes went to {a} and {b} [!respectively=>respectfully], [both of|`Both of` is right for two people.] "
         "[whom|After a preposition, `whom` is used for people.] [had|`Had` with a past participle places this before the prize-giving.] "
         "[trained|`Trained` is the past participle needed after `had`.] [for|`For` is used with a length of time.] {for}.",
         "first and second prizes", "`Respectively` means `in the order mentioned`; `respectfully` means `with respect`."),
        ("light and pain", {"what": "bright light|loud noise|strong smells", "a": "keep the door closed|stay in a separate room"},
         "Some patients are so [!sensitive=>sensible] to {what} that they [must|`Must` is followed by the plain verb.] {a}, [even|`Even` stands "
         "before the words it stresses.] [on|`On` is used with days.] days [when|`When` refers to a time.] the headache [is|`Is` agrees with the "
         "singular noun `headache`.] mild.",
         "to {what}", "`Sensitive to` means `easily affected by`; `sensible` means `showing good sense`."),
        ("film before the lecture", {"what": "lecture|concert|debate", "a": "short film|brief welcome|guided tour"},
         "The {what} will be [!preceded=>proceeded] by a {a}, [so|`So` introduces the result.] [guests|The plural is right because many people "
         "are meant.] [should|`Should` is followed by the plain verb.] arrive [no|`No later than` is a fixed phrase.] later [than|`Than` follows "
         "the comparative `later`.] six.",
         "by a {a}", "To `precede` is to come before; to `proceed` is to go on, and it has no passive."),
        ("storm at sea", {"what": "storm|gale|squall", "who": "crew|sailors|captain"},
         "With the {what} now [!imminent=>eminent], the {who} [lowered|`Lowered` is the simple past for a finished event.] the sails [and|`And` "
         "joins two actions in order.] [prepared|`Prepared` matches the past tense of `lowered`.] [to turn|`Prepare` is followed by `to` and the "
         "plain verb.] [back|`Turn back` is the correct combination, without `return`.].",
         "{what} now", "`Imminent` means `about to happen`; `eminent` means `famous and respected`."),
        ("city birds", {"what": "birds|foxes|squirrels", "a": "noise|light|traffic"},
         "{what} [that|`That` correctly introduces a clause about animals.] [move|`Move` agrees with the plural noun before `that`.] into cities "
         "must [!adapt=>adopt] to [higher|`Higher` is the correct comparative of `high`.] levels [of|`Levels of` something is the correct "
         "combination.] {a} than [those|`Those` stands for the plural `levels`.] in the countryside.",
         "must", "To `adapt to` something is to change so as to suit it; to `adopt` is to take something up, and it is not followed by `to`."),
        ("slow repairs", {"what": "pool|library|sports hall", "season": "spring|summer|winter"},
         "[Unfortunately|`Unfortunately` is an adverb commenting on the whole sentence.], the repairs will take a [!considerable=>considerate] "
         "amount of time, [which|`Which` here refers to the whole statement before it.] [means|`Means` is singular because it refers to one "
         "fact.] that the {what} [may|`May` is followed by the plain verb.] [not|`Not` stands between `may` and the verb.] reopen [until|`Not "
         "until` marks the earliest time.] {season}.",
         "amount of time", "`Considerable` means `large`; `considerate` means `kind and thoughtful`."),
    )),
)

ADVERBS = (
    Group("adverbs", "Easy", "Adjective or adverb next to the word it describes", (
        ("choir in the hall", {"what": "choir|children|visitors", "place": "hall|church|tent"},
         "Although the {place} [was|`Was` agrees with the singular noun before it.] [cold|`Cold` is an adjective after `was`.], the {what} sang "
         "[!beautifully=>beautiful], and the guests [asked|`Asked` stays in the past tense like the rest.] [for|`Ask for` something is the "
         "correct combination.] [another|`Another` is followed by a singular noun.] song.",
         "sang", "The word describes how they sang, so the adverb `beautifully` is needed."),
        ("fluent Spanish", {"name": "Tariq|Astrid|Mei", "lang": "Spanish|Turkish|Portuguese", "n": "six|eight"},
         "{name} speaks {lang} [!fluently=>fluent] because the family [lived|`Lived` is the simple past for a finished period.] [abroad|`Abroad` "
         "is an adverb and needs no preposition.] [for|`For` is used with a length of time.] {n} [years|The plural is right after `{n}`.] "
         "[and|`And` joins two reasons.] spoke nothing else at home.",
         "speaks {lang}", "The word describes how {name} speaks, so the adverb `fluently` is needed."),
        ("soup on the stove", {"what": "soup|stew|curry"},
         "The {what} smells [!delicious=>deliciously], but it is [still|`Still` means `up to now` and stands after `is`.] [too|`Too` before an "
         "adjective means `more than is good`.] hot [to eat|`Too` with an adjective is followed by `to` and the plain verb.], [so|`So` "
         "introduces the result.] [let|`Let` is the plain form, right for an instruction.] it cool first.",
         "smells", "Here `smells` works like `is` and describes the {what} itself, so the adjective `delicious` is needed."),
        ("deer on the road", {"who": "driver|cyclist|rider", "what": "deer|dog|child"},
         "[Early|`Early` is an adverb here and never takes -ly.] this morning, the {who} stopped [!suddenly=>sudden] [when|`When` introduces the "
         "time of the event.] a {what} [ran|`Ran` is the simple past of `run`.] [across|`Across` shows movement from one side to the other.] the "
         "[narrow|`Narrow` is an adjective describing `road`.] road.",
         "stopped", "The word describes how the {who} stopped, so the adverb `suddenly` is needed."),
        ("pleased manager", {"who": "manager|coach|conductor", "what": "results|progress|response"},
         "The {who} was [!extremely=>extreme] pleased [with|`Pleased with` something is the correct combination.] the {what} and "
         "[thanked|`Thanked` stays in the past tense like the rest.] [everyone|`Everyone` is the object of the verb.] [by|`By name` is a fixed "
         "phrase.] name [before|`Before` shows which event comes second.] leaving.",
         "pleased", "The word strengthens the adjective `pleased`, so the adverb `extremely` is needed."),
        ("tent instructions", {"what": "tent|bed|bicycle", "who": "people|campers"},
         "The instructions for the {what} are [!easy=>easily] to follow, [even|`Even` stands before the words it stresses.] [for|`For` shows who "
         "the opinion concerns.] people [who|`Who` refers to people.] [have|`Have` agrees with the plural noun `people`.] [never|`Never` stands "
         "between the parts of the verb.] put one together before.",
         "are", "After `are`, an adjective describes the instructions, so `easy` is needed."),
    )),
    Group("adverbs", "Medium", "The word described is not the nearest one, or the verb decides", (
        ("engine since March", {"what": "engine|pump|generator", "month": "March|July"},
         "The {what} has been running [!well=>good] [since|`Since` marks the starting point and goes with the present perfect.] it [was|`Was` is "
         "right for a finished event in the past.] repaired [in|`In` is used with months.] {month}, [and|`And` joins two facts that agree.] it "
         "uses [less|`Less` is used with things that cannot be counted, such as fuel.] fuel too.",
         "running", "The word describes how the {what} runs, so the adverb `well` is needed; `good` is an adjective."),
        ("sensible proposal", {"what": "proposal|estimate|schedule", "who": "directors|trustees|owners"},
         "At first sight the {what} seems [!reasonable=>reasonably], [although|`Although` introduces a contrast.] the {who} [have|`Have` agrees "
         "with the plural noun before it.] [not|`Not` stands between the parts of the verb.] [yet|`Yet` goes with a negative and the present "
         "perfect.] [seen|`Seen` is the past participle of `see`.] the full costs.",
         "seems", "`Seems` works like `is` and describes the {what} itself, so the adjective `reasonable` is needed."),
        ("documentary viewers", {"what": "documentary|exhibition|podcast", "who": "viewers"},
         "[Hundreds of|`Hundreds of` is the correct phrase for an unstated large number.] people found the {what} [!fascinating=>fascinated] and "
         "[wrote|`Wrote` matches the past tense of `found`.] [to|`Write to` someone is a correct combination.] the producers [asking|`Asking` "
         "shows what the letters did.] [for|`Ask for` something is the correct combination.] more.",
         "found the {what}", "The -ing form `fascinating` describes the thing that causes the feeling; `fascinated` describes the people who "
                             "feel it."),
        ("dry spring", {"what": "spring|summer|winter", "who": "farmers|fruit growers|foresters"},
         "The {what} was [!unusually=>unusual] dry, [so|`So` introduces the result.] the reservoir was [only|`Only` stands before the words it "
         "limits.] half [full|`Full` is an adjective after `was`.] and {who} [began|`Began` is the simple past of `begin`.] [to worry|`Begin` "
         "can be followed by `to` and the plain verb.].",
         "dry", "The word strengthens the adjective `dry`, so the adverb `unusually` is needed."),
        ("wrapped bandage", {"what": "bandage|cloth|strap", "part": "wrist|ankle|knee"},
         "The {what} must be [!carefully=>careful] wrapped [around|`Around` shows the position.] the {part}, [but|`But` introduces a limit.] not "
         "[so|`So` goes with the `that` which follows.] [tightly|`Tightly` is an adverb describing how it is wrapped.] that it [hurts|`Hurts` "
         "agrees with `it`.].",
         "wrapped", "The word describes how the {what} is wrapped, so the adverb `carefully` is needed."),
        ("early finish", {"who": "apprentice|carpenter|student", "what": "cabinet|model|painting"},
         "The {who} worked [!hard=>hardly] all week and [finished|`Finished` matches the past tense of `worked`.] the {what} two [days|The "
         "plural is right after `two`.] [early|`Early` is an adverb here and never takes -ly.], [which|`Which` here refers to the whole "
         "statement before it.] [surprised|`Surprised` stays in the past tense like the rest.] everyone.",
         "worked", "The adverb meaning `with great effort` is `hard`; `hardly` means `almost not`."),
    )),
    Group("adverbs", "Hard", "Words between the adjective or adverb and what it describes", (
        ("bare walls", {"what": "walls|railings|statues", "with": "ivy|roses|flags"},
         "The {what}, [once|`Once` means `at some time in the past`.] [covered|`Covered` is a past participle meaning `that were covered`.] "
         "[in|`Covered in` something is a correct combination.] {with}, now look [!bare=>barely] and [rather|`Rather` can limit an adjective.] "
         "[neglected|`Neglected` is a participle used as an adjective.].",
         "now look", "`Look` works like `are` and describes the {what} themselves, so the adjective `bare` is needed; `barely` means `only just`."),
        ("two versions", {"what": "stories|melodies|designs", "place": "different countries"},
         "The two {what} are [!surprisingly=>surprising] similar, [given|`Given that` means `when we consider that`.] that [they|`They` refers "
         "to the plural `{what}`.] were [produced|`Produced` is the past participle, which the passive needs.] [by|`By` names the people who did "
         "the work in the passive.] people [who|`Who` refers to people.] had never met.",
         "similar", "The word tells us how similar the {what} are, so it describes an adjective and must be the adverb `surprisingly`."),
        ("evidence from both sides", {"who": "judge|referee|inspector", "what": "evidence|photographs|letters"},
         "The {who} studied the {what} [presented|`Presented` is a past participle meaning `that were presented`.] [by|`By` names the people who "
         "did the presenting.] both sides [!thoroughly=>thorough] [before|`Before` is followed by the -ing form.] [reaching|After the "
         "preposition `before`, the -ing form is needed.] a decision [that|`That` correctly introduces a clause about a thing.] pleased nobody.",
         "studied", "The word describes how the {who} studied, although other words come between, so the adverb `thoroughly` is needed."),
        ("dark stairway", {"what": "stairway|corridor|courtyard", "where": "library|hostel|station"},
         "The [!poorly=>poor] lit {what} [at|`At the back of` is a fixed phrase.] the back of the {where} [has|`Has` agrees with the singular "
         "subject, not with the noun next to it.] [caused|`Caused` is the past participle needed after `has`.] [several|`Several` goes with a "
         "plural noun.] accidents [since|`Since` marks the starting point and goes with the present perfect.] May.",
         "lit", "The word tells us how the {what} is lit, so it describes a participle and must be the adverb `poorly`."),
        ("failed talks", {"what": "negotiations|talks|discussions", "n": "three|five|six"},
         "The {what}, [which|`Which` refers to a thing.] [lasted|`Lasted` is the simple past for a finished period.] [for|`For` is used with a "
         "length of time.] {n} weeks, proved [!unsuccessful=>unsuccessfully], and the two firms [went|`Went` is the simple past of `go`.] "
         "[their|`Their` refers to the plural noun `firms`.] separate ways.",
         "proved", "`Prove` here means `turn out to be` and describes the {what} themselves, so the adjective `unsuccessful` is needed."),
        ("greenhouse at night", {"what": "greenhouse|storeroom|incubator", "a": "seedlings|samples|eggs"},
         "The temperature [inside|`Inside` needs no `of` after it.] the {what} must remain [!constant=>constantly] [throughout|`Throughout` "
         "means `during the whole of`.] the night, [because|`Because` introduces the reason.] the {a} [are|`Are` agrees with the plural noun "
         "before it.] [easily|`Easily` is an adverb describing `damaged`.] damaged by cold.",
         "must remain", "`Remain` works like `be` and describes the temperature itself, so the adjective `constant` is needed."),
    )),
)

STRUCTURE = (
    Group("structure", "Easy", "Joining words in short sentences", (
        ("late bus", {"what": "bus|train|taxi", "name": "Carla|Ibrahim|Noor", "why": "interview|rehearsal|exam"},
         "[!Although=>Despite] the {what} was late, {name} [arrived|`Arrived` stays in the past tense like the rest.] [in time|`In time for` "
         "something is the correct combination.] for the {why} and [answered|`Answered` matches the past tense of `arrived`.] [every|`Every` is "
         "followed by a singular noun.] question [well|`Well` is an adverb describing how the questions were answered.].",
         "the {what} was late", "A clause with its own verb follows, so the conjunction `although` is needed; `despite` is followed by a noun or "
                                "an -ing form."),
        ("full cafe", {"what": "cafe|dining room|canteen", "place": "square|garden|courtyard"},
         "The {what} was [already|`Already` stands after the verb `was`.] [full|`Full` is an adjective after `was`.], [!so=>because of] we "
         "[ate|`Ate` is the simple past of `eat`.] our lunch [outside|`Outside` is an adverb and needs no preposition.] [in|`In` is the usual "
         "preposition here.] the {place}.",
         "we", "The second clause gives the result of the first, so `so` is needed; `because of` can only stand before a noun."),
        ("broken printer", {"what": "printer|projector|coffee machine", "n": "second|third|top"},
         "The {what} [here|`Here` is an adverb of place.] is [!broken, so=>broken,] we will [have|`Will` is followed by the plain form `have`.] "
         "[to use|`Have` is followed by `to` and the plain verb when it means `must`.] the one [on|`On` is used with floors of a building.] the "
         "{n} floor.",
         "we will", "Two complete sentences cannot be joined by a comma alone; a joining word such as `so` is needed."),
        ("hotel extras", {"a,b": "a pool/a gym|a garden/a playground|a library/a small cinema"},
         "The hotel [has|`Has` agrees with the singular noun `hotel`.] both {a} [!and=>or] {b}, [which|`Which` refers to things.] guests [can "
         "use|`Can` is followed by the plain form `use`.] free of charge [until|`Until` marks the end of the period.] ten [every|`Every` is "
         "followed by a singular noun.] evening.",
         "both", "`Both` is always paired with `and`."),
        ("cold soup", {"what,b": "soup/fresh|bread/cheap|coffee/strong", "name": "Ivan|Paloma|Kenji"},
         "The {what} was neither hot [!nor=>or//and] {b}, [so|`So` introduces the result.] {name} [sent|`Sent` is the simple past of `send`.] "
         "[it|`It` refers to the singular `{what}`.] [back|`Send back` is a correct combination.] [to|`To` shows the direction.] the kitchen.",
         "neither", "`Neither` is paired with `nor`."),
        ("icy road", {"what,a": "road/icy|bridge/closed|path/flooded", "who": "school|clinic|market"},
         "[!Because=>Because of] the {what} was {a}, the {who} [opened|`Opened` is the simple past for a finished event.] an hour [later|`Later` "
         "is the correct comparative of `late`.] [than|`Than` follows a comparative.] usual, [which|`Which` here refers to the whole statement "
         "before it.] [confused|`Confused` stays in the past tense like the rest.] some people.",
         "the {what} was {a}", "A clause with its own verb follows, so `because` is needed; `because of` can only stand before a noun."),
    )),
    Group("structure", "Medium", "Pairs of joining words, and clauses that need a main verb", (
        ("second shop", {"who": "founders|sisters|partners", "what": "shop|bakery|studio"},
         "Despite [!having=>they had] very [little|`Little` is used with things that cannot be counted, such as money.] money, the {who} "
         "[opened|`Opened` is the simple past for a finished event.] a second {what} [within|`Within a year` means `in less than a year`.] a "
         "year [of|`Within a year of` an event is the correct combination.] [starting|After the preposition `of`, the -ing form is needed.].",
         "Despite", "`Despite` is a preposition, so it is followed by a noun or an -ing form, not by a clause with its own subject and verb."),
        ("popular tram", {"what,other": "tram/bus|night train/coach|ferry/hydrofoil"},
         "The {what} is not only cheaper [!but also=>and also] [much|`Much` can strengthen a comparative.] [quieter|`Quieter` is a correct "
         "comparative of `quiet`.] than the {other}, [which|`Which` here refers to the whole statement before it.] [explains|`Explains` is "
         "singular because it refers to one fact.] [its|`Its` is the possessive form, without an apostrophe.] popularity.",
         "not only", "`Not only` is paired with `but also`."),
        ("hard exam", {"what": "exam|puzzle|climb", "who": "students"},
         "Although the {what} was difficult, [!most=>but most] {who} [managed|`Managed` stays in the past tense like the rest.] [to "
         "finish|`Manage` is followed by `to` and the plain verb.] [it|`It` refers to the singular `{what}`.] in [less|`Less than` is right for "
         "an amount of time.] than the time [allowed|`Allowed` is a past participle meaning `that was allowed`.].",
         "Although", "`Although` already joins the two clauses and shows the contrast, so `but` must not be added."),
        ("old library", {"year": "1965|1978|1982", "extra": "a small garden|a reading room|a rare map collection"},
         "The library, which [opened|`Opened` is the simple past, which fits a year in the past.] [in|`In` is used with years.] {year}, "
         "[!has=>having] [more than|`More than` can stand before a number.] forty thousand books [and|`And` joins the two things the library "
         "has.] {extra} [that|`That` correctly introduces a clause about a thing.] [is|`Is` agrees with the singular noun before `that`.] open "
         "to everyone.",
         "The library, which", "The main subject `the library` still needs a main verb, `has`; with `having` the words would not form a complete "
                               "sentence."),
        ("heavy box", {"what": "box|wardrobe|statue", "place": "attic|top floor|terrace"},
         "The {what} was so heavy [!that=>as//than] it [took|`Took` is the simple past of `take`.] three people [to carry|`It takes` someone is "
         "followed by `to` and the plain verb.] it [up|`Up` shows the direction.] the stairs [to|`To` shows the end point.] the {place}.",
         "so heavy", "`So` with an adjective is followed by `that` to introduce the result."),
        ("roof decision", {"what": "roof|boiler|stage", "who": "owners|trustees|tenants"},
         "The {who} have not decided whether to repair the {what} [!or=>nor] replace it [entirely|`Entirely` is an adverb describing "
         "`replace`.], [since|`Since` introduces the reason here.] [both|`Both` goes with a plural noun and means two.] options [are|`Are` "
         "agrees with the plural noun `options`.] [expensive|`Expensive` is an adjective after `are`.].",
         "whether", "`Whether` is paired with `or`."),
    )),
    Group("structure", "Hard", "Word order after a negative opening, fragments and run-on sentences", (
        ("lights go out", {"who": "speaker|pianist|actor", "what": "hall"},
         "No sooner had the {who} [begun|`Begun` is the past participle of `begin`, needed after `had`.] [!than=>that//then] the lights "
         "[went|`Went` is the simple past of `go`.] out, [leaving|`Leaving` shows the result of the event.] the whole {what} [in|`In darkness` "
         "is the usual phrase.] [complete|`Complete` is an adjective describing `darkness`.] darkness.",
         "No sooner", "`No sooner` contains a comparative, `sooner`, so it is completed by `than`."),
        ("firm's admission", {"what": "report|letter|recording", "who": "firm|manager|company"},
         "Not until the {what} [was|`Was` agrees with the singular noun before it.] [published|`Published` is the past participle, which the "
         "passive needs.] [!did the {who} admit=>the {who} admitted] [that|`That` introduces what was admitted.] the tests [had|`Had` with a "
         "past participle places this before the admission.] [failed|`Failed` is the past participle needed after `had`.].",
         "Not until", "After an opening with `not until`, the main clause has question order, with the helping verb before the subject."),
        ("market proposal", {"what": "market|bus stop|fountain", "who": "traders|residents|shop owners"},
         "The proposal to move the {what}, [which|`Which` refers to a thing.] many {who} [strongly|`Strongly` is an adverb describing "
         "`opposed`.] [opposed|`Opposed` takes a direct object, without `to`.], [!was=>being] withdrawn [after|`After` introduces the period "
         "that had passed.] [only|`Only` stands before the words it limits.] a week.",
         "The proposal", "The main subject `the proposal` still needs a main verb, `was`; with `being` the words would not form a complete "
                         "sentence."),
        ("harbour pilot", {"who": "pilot|captain|engineer", "n": "thirty|twenty|forty"},
         "The {who} who [guided|`Guided` is the simple past for a finished period.] ships [through|`Through` shows movement from one end to the "
         "other.] the narrow channel [for|`For` is used with a length of time.] {n} years [!has=>he has//she has] [finally|`Finally` is an "
         "adverb and can stand between the parts of the verb.] decided [to retire|`Decide` is followed by `to` and the plain verb.].",
         "The {who} who", "The subject of `has decided` is already there, `the {who}`, so a second subject must not be added."),
        ("demand for tickets", {"what": "exhibition|garden|gallery", "a": "week|month"},
         "Such was the demand for tickets [!that=>than//which] the museum [had|`Had to` is the past of `must`.] [to keep|`Had` is followed by "
         "`to` and the plain verb when it means `must`.] the {what} [open|`Open` is an adjective describing the thing that is kept so.] "
         "[for|`For` is used with a length of time.] [another|`Another` can stand before a length of time.] {a}.",
         "Such was the demand", "`Such` at the start is completed by `that`, which introduces the result."),
        ("trial results", {"what": "trial|survey|excavation", "month": "May|July"},
         "The {what} [ended|`Ended` is the simple past, which fits a finished event.] in [!{month}; however,=>{month}, however,] the results "
         "were [not|`Not` stands between the parts of the verb.] [published|`Published` is the past participle, which the passive needs.] "
         "[until|`Not until` marks the earliest time.] the [following|`Following` is an adjective meaning `next`.] year.",
         "the results were", "`However` cannot join two complete sentences after a comma; a semicolon or a full stop is needed before it."),
    )),
)

CONDITIONALS = (
    Group("conditionals", "Easy", "Verb forms in everyday conditions", (
        ("match tomorrow", {"what": "match|concert|ceremony", "n": "two hundred|five hundred"},
         "If it [!rains=>will rain] tomorrow, the {what} [will be|`Will be` is right in the main clause for a future result.] [moved|`Moved` is "
         "the past participle, which the passive needs.] [to|`To` shows the direction.] the sports hall, [which|`Which` refers to a thing.] can "
         "[hold|`Can` is followed by the plain form `hold`.] {n} people.",
         "If it", "After `if`, a possible future event is put in the present tense: `rains`."),
        ("door button", {"what": "door|gate|window", "col": "green|red|round"},
         "If you press the {col} button, the {what} [!opens=>opened] [automatically|`Automatically` is an adverb describing the verb.] "
         "[and|`And` joins two actions of the same subject.] [then|`Then` shows the order of events.] it closes again [after|`After` introduces "
         "the period that passes.] [about|`About` before a number means `roughly`.] ten seconds.",
         "If you press", "The sentence states what always happens, so the present tense is used in both parts: `press` and `opens`."),
        ("missing parcel", {"what": "parcel|delivery|courier", "when": "by noon|before lunch|this afternoon"},
         "Unless the {what} [!arrives=>will arrive] {when}, we [will|`Will` is right in the main clause for a future result.] [have|`Will` is "
         "followed by the plain form `have`.] [to call|`Have` is followed by `to` and the plain verb when it means `must`.] the supplier "
         "[and|`And` joins two actions.] ask [for|`Ask for` something is the correct combination.] our money back.",
         "Unless", "After `unless`, a possible future event is put in the present tense: `arrives`."),
        ("hotel advice", {"what": "hotel|flight|guide", "season": "summer|spring"},
         "If I [!were=>would be] you, I would book the {what} [soon|`Soon` is an adverb saying when.], [because|`Because` introduces the reason.] "
         "prices [usually|`Usually` is an adverb of frequency and stands before the verb.] [rise|`Rise` takes no object and agrees with the "
         "plural noun `prices`.] [in|`In` is used with seasons.] {season}.",
         "you, I would", "The situation is imagined, as `would` shows, so the form is `if I were you`."),
        ("closed office", {"what": "office|shop|front gate", "it": "package|key|envelope"},
         "If the {what} is closed, please [!leave=>leaving//left] the {it} [next|`Next door` is a fixed phrase.] door [and|`And` joins two "
         "instructions.] [ask|`Ask` is the plain form, right for an instruction.] [for|`Ask for` something is the correct combination.] a "
         "[signed|`Signed` is a participle used as an adjective.] receipt.",
         "please", "An instruction uses the plain form of the verb: `leave`."),
        ("start of the meeting", {"what": "meeting|lesson|tour", "name": "Ravi|Helena|Musa"},
         "We will start the {what} when {name} [!arrives=>will arrive], [so|`So` introduces the result.] please [take|`Take` is the plain form, "
         "right for an instruction.] a seat [and|`And` joins two instructions.] [help|`Help yourself to` something is the correct phrase.] "
         "yourself [to|`Help yourself to` something is the correct phrase.] coffee.",
         "We will start the {what} when", "After `when`, a future event is put in the present tense: `arrives`."),
    )),
    Group("conditionals", "Medium", "Imagined and past conditions", (
        ("Sunday deliveries", {"who": "company|bakery|farm shop", "what": "drivers|vans"},
         "If the {who} had more {what}, it [!could deliver=>can deliver//will deliver] orders [on|`On` is used with days of the week.] Sundays "
         "[as well|`As well` means `also` and stands at the end.], [which|`Which` here refers to the whole statement before it.] customers "
         "[would|`Would` is right for an imagined result.] [appreciate|`Would` is followed by the plain form `appreciate`.].",
         "had more {what}", "The past form `had` shows that the situation is imagined, so the result takes `could` or `would`."),
        ("strike warning", {"who": "passengers|tourists|players", "what": "strike|road closure|storm"},
         "If the {who} had known [about|`Know about` an event is a correct combination.] the {what}, they [!would have taken=>will have "
         "taken//took] an [earlier|`Earlier` is the correct comparative of `early`.] train [and|`And` joins two results.] [avoided|`Avoided` is "
         "a past participle that shares `would have`.] the [long|`Long` is an adjective describing `delay`.] delay.",
         "had known", "`Had known` shows an imagined past, so the result takes `would have` and a past participle."),
        ("cracked pipe", {"what": "pipe|valve|tank", "place": "basement|kitchen|workshop"},
         "If the {what} [!had been=>would have been] [checked|`Checked` is the past participle, which the passive needs.] [in|`In` is used with "
         "seasons.] spring, the {place} would not [have|`Would` is followed by the plain form `have`.] flooded [during|`During` is followed by a "
         "noun phrase.] the storm [last|`Last week` needs no preposition.] week.",
         "would not", "`Would have` belongs in the result; after `if`, an imagined past takes the past perfect, `had been`."),
        ("holiday plants", {"what": "plants|seedlings|orchids", "who": "owners|gardeners"},
         "The {what} will survive [as long|`As long as` means `on condition that`.] as they [!are watered=>will be watered] [at least|`At least` "
         "names the smallest amount that is enough.] once [a|`Once a week` is the usual phrase.] week [while|`While` introduces the time during "
         "which something is true.] the {who} [are|After `while`, the present is used for a future time.] away.",
         "they", "After `as long as`, a future condition is put in the present tense: `are watered`."),
        ("guide's languages", {"who": "guide|receptionist|driver", "lang": "German|Arabic|Korean", "firm": "agency|hotel"},
         "If the {who} [!spoke=>speaks] {lang}, the {firm} would [probably|`Probably` is an adverb and can stand between the parts of the verb.] "
         "[need|`Would` is followed by the plain form `need`.] [fewer|`Fewer` is used with things that can be counted.] interpreters [for|`For` "
         "shows the purpose.] [its|`Its` is the possessive form, without an apostrophe.] tours.",
         "would", "`Would` shows that the situation is imagined, so the verb after `if` is in the past form: `spoke`."),
        ("spare battery", {"name": "Zanele|Oskar|Minh", "what": "spare battery|second map|raincoat"},
         "{name} would not have turned back if the group [!had brought=>would have brought] a {what}, [but|`But` introduces the contrast.] "
         "[nobody|`Nobody` already contains the negative, so the verb needs none.] [thought|`Thought` is the simple past of `think`.] [of|`Think "
         "of` something is a correct combination.] [it|`It` refers to the singular `{what}`.] in time.",
         "would not have turned back if", "`Would have` belongs in the result; after `if`, an imagined past takes the past perfect, `had brought`."),
    )),
    Group("conditionals", "Hard", "Conditions without `if`, and conditions that mix two times", (
        ("fuel at sea", {"what": "boat|launch|yacht", "who": "crew|owner|skipper"},
         "Had the {who} [!checked=>checking//checks] the fuel [before|`Before` can be followed by the -ing form.] [leaving|After the preposition "
         "`before`, the -ing form is needed.], the {what} would not [have|`Would` is followed by the plain form `have`.] [run|`Run` is also the "
         "past participle, needed after `have`.] out so [far|`Far from` a place is the correct combination.] from land.",
         "Had the {who}", "`Had the {who} checked` means `if the {who} had checked`; after `had`, the past participle `checked` is needed."),
        ("flood warning", {"what": "warning|message|forecast", "who": "villagers|farmers|campers"},
         "Had the {what} been [sent|`Sent` is the past participle of `send`, needed for the passive.] [earlier|`Earlier` is the correct "
         "comparative of `early`.], the {who} [!would have had=>will have had//have had] time [to move|`Time` is followed by `to` and the plain "
         "verb.] [their|`Their` refers to the plural noun `{who}`.] things [to|`To` shows the direction.] higher ground.",
         "Had the {what} been", "`Had the {what} been` means `if the {what} had been`, an imagined past, so the result takes `would have` and a "
                                "past participle."),
        ("alarm instructions", {"what": "alarm|bell|siren", "where": "outside|in the yard|by the gate"},
         "Should the {what} [!sound=>sounds//sounded] [during|`During` is followed by a noun phrase.] the performance, please leave the building "
         "[by|`Leave by` an exit is a correct combination.] the [nearest|`Nearest` is the superlative, right for one out of many.] exit "
         "[and|`And` joins two instructions.] [wait|`Wait` is the plain form, right for an instruction.] {where}.",
         "Should the {what}", "`Should the {what} sound` means `if the {what} sounds`; after `should`, the plain form of the verb is needed."),
        ("valley and dam", {"place": "valley|plain", "what": "forest|farmland|orchards", "n": "1950s|1960s"},
         "If the dam had not been built [in|`In` is used with decades.] the {n}, the {place} [!would still be=>will still be//is still] "
         "[covered|`Covered` is the past participle used after `be`.] [with|`Covered with` something is a correct combination.] {what} today, "
         "[as|`As` introduces a comment here.] [old|`Old` is an adjective describing `photographs`.] photographs suggest.",
         "had not been built", "The condition is an imagined past and the result an imagined present, so the result takes `would`: `would still "
                               "be`."),
        ("generous gift", {"what": "museum|orchestra|youth club", "who": "visitor|member|teacher"},
         "The {what} would have [closed|`Closed` is the past participle needed after `would have`.] [years|`Years ago` is a fixed phrase and "
         "needs no preposition.] ago [!had it not=>if it would not have] received a [generous|`Generous` is an adjective describing `gift`.] "
         "gift [from|`A gift from` someone is the correct combination.] a [former|`Former` is an adjective meaning `earlier`.] {who}.",
         "would have", "`Had it not received` means `if it had not received`; `would have` belongs only in the result."),
        ("copper price", {"what": "copper|tin|salt", "n": "months|weeks"},
         "Were the price of {what} [!to fall=>falls//fell] [sharply|`Sharply` is an adverb describing `fall`.], several small mines "
         "[would|`Would` is right for an imagined result.] [have|`Would` is followed by the plain form `have`.] [to close|`Have` is followed by "
         "`to` and the plain verb when it means `must`.] [within|`Within` means `in less than`.] {n}.",
         "Were the price", "`Were the price to fall` means `if the price fell`; in this order `were` is followed by `to` and the plain verb."),
    )),
)

GROUPS = (*IDIOM, *WORDS, *ADVERBS, *STRUCTURE, *CONDITIONALS)
