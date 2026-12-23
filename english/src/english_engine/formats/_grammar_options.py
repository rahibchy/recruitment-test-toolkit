"""The sentences behind sentence correction: agreement, tense, pronouns, parallelism, modifiers and comparisons.

Each frame: name, slots, sentence with ___ for the underlined part, the right version, and why it is right. The right version
marks the places where it can go wrong: [has=>have|why have is wrong//had|why had is wrong]. The wrong versions are made from it
with one or two of these mistakes. A reason of one word stands for a sentence in MISTAKES (_grammar.py). A frame with a sixth part
lists its wrong versions in full instead, as "version|why it is wrong". The other notation is explained in _grammar.py.

Every mistake is one that a fluent but careless writer makes, and one on which British and American usage agree.
"""
from __future__ import annotations

from ._grammar import Group

AGREEMENT = (
    Group("agreement", "Easy", "Verb form for a subject close to it", (
        ("boxes on a shelf", {"what": "spare parts|old maps|seed packets", "day": "Monday|last week"},
         "The {box~boxes} of {what} ___ since {day}.",
         "[{has~have} been=>{has^have} been|The subject is `{box~boxes}`, which is {singular~plural}.//{was~were}|perfect//{is~are}|perfect] "
         "[on=>in|`On` is used for things that stand on a shelf.] the bottom shelf",
         "The subject is `{box~boxes}`, and `since {day}` covers a time up to now, so the verb is `{has~have} been`."),
        ("new passes", {"where": "on the second floor|in the archive|in the kitchen", "what": "pass|locker key|uniform"},
         "Everyone who works {where} ___ Friday.",
         "[needs=>need|`Everyone` is singular, so the verb must be `needs`.] [to collect=>collecting|`Need` is followed by `to` and the plain "
         "verb.] a new {what} [by=>until|`By` names the latest time for one action; `until` is for something that goes on.]",
         "`Everyone` is singular, so the verb is `needs`."),
        ("empty chairs", {"what": "chairs|guests|lamps", "where": "front row|meeting room|garden"},
         "___ usual in the {where} when we arrived.",
         "There [were=>was|After `there`, the verb agrees with the plural `{what}`.//are|`When we arrived` calls for the past tense.] "
         "[fewer=>less|fewer] {what} [than=>then|than]",
         "After `there`, the verb agrees with the noun that follows, `{what}`, and things that can be counted take `fewer`."),
        ("hall furniture", {"where": "waiting room|staff room|entrance hall", "when": "spring|summer|month"},
         "___ replaced last {when}.",
         "The [furniture=>furnitures|`Furniture` cannot be counted, so it has no plural.] in the {where} [was=>were|`Furniture` is singular, so "
         "the verb must be `was`.//has been|`Last {when}` is a finished time, so the present perfect does not fit.]",
         "`Furniture` cannot be counted and is singular, so the verb is `was`."),
        ("news from the islands", {"where": "islands|two camps|northern villages"},
         "This morning the news from the {where} ___ we had feared.",
         "[was=>were|`News` is singular although it ends in -s.//are|`News` is singular although it ends in -s.] [better=>more better|double] "
         "[than=>then|than]",
         "`News` is singular although it ends in -s, so the verb is `was`."),
    )),
    Group("agreement", "Medium", "A phrase between subject and verb, with a second mistake to avoid", (
        ("picture labels", {"what": "paintings|statues|carpets"},
         "Each of the {what} in the two rooms ___ title and date.",
         "[has=>have|The subject is the singular `each`, not `{what}` or `rooms`.] a label [that shows=>that show|`That` stands for the singular "
         "`label`, so the verb is `shows`.//shows|Nothing joins this second verb to the sentence.] [its=>it's|its]",
         "The subject is `each`, which is singular, so the verb is `has`."),
        ("people at work", {"how": "cycle to work|work at night|grow vegetables", "year": "2015|2018"},
         "The number of people ___ since {year}.",
         "who {how} [has=>have|The subject is the singular `the number`, not `people`.] [grown=>grew|After `has`, the past participle `grown` is "
         "needed.] [steadily=>steady|adverb]",
         "The subject is `the number`, which is singular, so the verb is `has grown`."),
        ("quality of prints", {"what,done": "photographs/printed|repairs/done|recordings/made"},
         "The quality of the {what} ___.",
         "[depends=>depend|The subject is the singular `quality`, not `{what}`.] [on=>of|`Depend` is followed by `on`.] how "
         "[carefully=>careful|adverb] they are {done}",
         "The subject is `quality`, which is singular, so the verb is `depends`."),
        ("rescue at sea", {"who": "captain|cook|engineer", "by": "ferry|helicopter|tanker"},
         "The {who}, together with three sailors, ___.",
         "[was=>were|The subject is `the {who}` alone; `together with` does not make it plural.//has been|`Last night` is a finished time, so the "
         "present perfect does not fit.] rescued last night by a {by} that [was=>were|`That` stands for the singular `{by}`.] passing",
         "`Together with three sailors` is only an addition; the subject is `the {who}`, so the verb is `was`."),
        ("locking up", {"a": "manager|caretaker|head cook", "what": "building|storeroom|gate"},
         "Either the {a} or the assistant ___ every evening.",
         "[locks=>lock|With `either ... or`, the verb agrees with the singular `assistant`.] the {what} and [sets=>set|The verb must agree with "
         "the singular `assistant`, like the one before it.//setting|`And` joins two verbs of the same form.] the alarm",
         "Two singular nouns joined by `either ... or` take singular verbs: `locks` and `sets`."),
    )),
    Group("agreement", "Hard", "Several verbs, each with a subject that is far away or follows it", (
        ("museum visitors", {"what": "museum|castle|aquarium", "why": "entry prices went up twice|two rooms were closed"},
         "According to the {what}'s annual report, ___, although {why} in the same period.",
         "the number of visitors who [come=>comes|`Who` stands for the plural `visitors`, so the verb is `come`.] from abroad [has=>have|The "
         "subject is the singular `the number`, not `visitors`.] [risen=>rose|After `has`, the past participle `risen` is needed.] since the shop "
         "opened",
         "The subject of `has risen` is the singular `the number`, while `who come` agrees with `visitors`."),
        ("closing the branches", {"what": "branches|shops|workshops", "month": "March|June", "who": "employees|families"},
         "The decision to close the three smallest {what}, which had been losing money for years, ___.",
         "[was=>were|The subject is the singular `the decision`, not `{what}` or `years`.] announced in {month} and [has=>have|The subject is "
         "still the singular `the decision`.] already [affected=>effected|affect] forty {who}",
         "The subject of both verbs is `the decision`, which is singular: `was announced` and `has affected`."),
        ("instruments on tour", {"what": "instruments|costumes|microphones", "who": "players|singers"},
         "Every one of the {what} that ___ before the first concert of the tour.",
         "the {who} [bring=>brings|The subject of this verb is the plural `{who}`.] with them [has=>have|The subject is the singular `every one`, "
         "not `{what}` or `{who}`.] to be checked and [cleaned=>clean|After `be`, both verbs must be past participles.]",
         "`Bring` agrees with `{who}`, but the main verb agrees with the singular `every one`: `has`."),
        ("statues behind a curtain", {"what": "statues|carvings|marble figures", "place": "castle|hotel|library"},
         "At the far end of the long corridor, behind a heavy curtain, ___ since the {place} was sold.",
         "[stand=>stands|The subject is the plural `{what}`, which follows the verb.] two {what} [whose=>who's|whose] faces nobody "
         "[has=>have|`Nobody` is singular, so the verb is `has`.] seen",
         "The word order is turned round: the subject `two {what}` follows the verb, which is therefore `stand`."),
        ("prize architects", {"who": "{architect~architects}|{designer~designers}", "what": "libraries|stations|bridges"},
         "The {who} whose drawings for the two new {what} won the competition ___ at a time.",
         "still [{works~work}=>{works^work}|The subject is `the {who}`, not `drawings` or `{what}`.] from home and rarely "
         "[{accepts~accept}=>{accepts^accept}|The subject is still `the {who}`, which is {singular~plural}.] more than one "
         "[project=>projects|After `more than one`, the noun is singular.]",
         "The subject of both verbs is `the {who}`, which is {singular~plural}: `{works~work}` and `{accepts~accept}`."),
    )),
)

TENSE = (
    Group("tense", "Easy", "Verb form that one nearby word decides", (
        ("years at the library", {"name": "Ana|Deniz|Kofi", "where": "library|airport|bakery", "year": "2018|2020"},
         "{name} ___ at the {where} since {year}.",
         "[has worked=>works|perfect//worked|perfect//is working|perfect//have worked|The subject is one person, so the verb is `has`.]",
         "`Since {year}` covers a time from the past up to now, so the present perfect is needed."),
        ("leaking boiler", {"who": "plumber|caretaker|engineer", "what": "boiler|tap|dishwasher"},
         "The {who} ___ the {what} yesterday afternoon.",
         "[came=>has come|`Yesterday afternoon` is a finished time, so the simple past is needed.//comes|`Yesterday afternoon` calls for the past "
         "tense.] [to repair=>for repair|Purpose is shown by `to` and the plain verb.//for repairing|Purpose is shown by `to` and the plain verb.]",
         "`Yesterday afternoon` is a finished time, so the simple past `came` is needed, and `to repair` shows the purpose."),
        ("form to sign", {"what": "form|contract|receipt", "when": "the end of the month|Friday"},
         "The {what} ___ to the office before {when}.",
         "must [be=>to be|`Must` is never followed by `to`.] signed and [returned=>return|The passive needs the past participle "
         "`returned`.//returning|`And` joins two past participles here.]",
         "After `must`, the passive is formed with `be` and the past participles `signed` and `returned`."),
        ("lights out", {"what": "dinner|a lesson|a meeting"},
         "We ___ when the lights went out.",
         "[were having {what}=>are having {what}|The lights went out in the past, so the action in progress must be in the past too.//have had "
         "{what}|The present perfect does not go with a finished time.//was having {what}|The subject is `we`, so the verb is `were`.//have been "
         "having {what}|The present perfect does not go with a finished time.]",
         "The longer action was in progress in the past when the lights went out, so `were having` is needed."),
        ("painted fence", {"name": "Luis|Amina|Piotr", "what": "fence|kitchen|boat", "for": "party|wedding|festival"},
         "Yesterday {name} ___ the {what}, just in time for the {for}.",
         "[finished=>has finished|`Yesterday` is a finished time, so the simple past is needed.] [painting=>to paint|`Finish` is followed by the "
         "-ing form.//paint|`Finish` is followed by the -ing form.]",
         "`Yesterday` calls for the simple past, and `finish` is followed by the -ing form."),
    )),
    Group("tense", "Medium", "Order of events, with a second verb that must fit", (
        ("doctor's arrival", {"who": "doctor|nurse|ambulance", "what": "pain|fever|swelling"},
         "By the time the {who} arrived, ___.",
         "the {what} [had=>has|`Arrived` places the events in the past, so the past perfect is needed.] [disappeared=>been disappeared|`Disappear` "
         "has no object, so it cannot be passive.] and the patient [was=>is|`Arrived` places the events in the past.] asleep",
         "The {what} was gone before another past event, so the past perfect `had disappeared` is needed."),
        ("buses next year", {"who": "company|airport|city", "what": "buses|vans|taxis"},
         "By the end of next year, the {who} ___ electric ones.",
         "[will have=>has|`By the end of next year` looks back from the future, so the future perfect is needed.//had|`By the end of next year` "
         "looks back from the future, so the future perfect is needed.] replaced [its=>it's|its] old {what} [with=>to|`Replace` one thing is "
         "followed by `with` another.]",
         "`By the end of next year` looks back from a point in the future, so the future perfect is needed."),
        ("rebuilt stadium", {"what": "stadium|station|market hall", "year": "1970|1985"},
         "The old {what} opened in {year} and ___.",
         "[has been=>was|`Since then` covers a time up to now, so the present perfect is needed.//have been|The subject is singular, so the verb "
         "is `has`.] [rebuilt=>rebuild|The passive needs the past participle `rebuilt`.] twice since [then=>than|`Than` belongs to a comparison; "
         "the word for that time is `then`.]",
         "`Since then` covers a time up to now, and the building did not rebuild itself, so `has been rebuilt` is needed."),
        ("night shift", {"who": "Nurses|Bakers|Security guards"},
         "{who} who work at night ___ the day.",
         "soon get [used=>use|The fixed phrase is `get used to`.] to [sleeping=>sleep|In `get used to`, the word `to` is a preposition, so the "
         "-ing form follows.] [during=>while|`While` is followed by a clause; before a noun, `during` is needed.]",
         "In `get used to`, the word `to` is a preposition, so the -ing form follows."),
        ("guide's questions", {"who": "guide|clerk|driver"},
         "The {who} wanted to know ___.",
         "where [we had been=>had we been|question//we had went|After `had`, a past participle is needed, and `went` is not one.] and what [we "
         "wanted=>did we want|question]",
         "Indirect questions have the word order of a statement: `where we had been` and `what we wanted`."),
    )),
    Group("tense", "Hard", "Three or more verbs whose times must fit together", (
        ("letters under the floor", {"what": "ink|address|signature", "place": "post office|school|mill"},
         "When the letters were finally found in 1998, ___ faded completely in the damp air of the old {place}.",
         "they had been [lying=>laying|lie] there for [so=>such|`Such` stands before a noun; before `long` alone, `so` is needed.] long that the "
         "{what} [had=>has|`In 1998` places the fading in the past, so the past perfect is needed.]",
         "Both `had been lying` and `had faded` look back from the past event `were found`."),
        ("repeated survey", {"what": "survey|experiment|trial", "who": "technicians|assistants|students"},
         "The {what} will be repeated as soon as ___.",
         "the new equipment [has been=>will be|After `as soon as`, a future event is not put in the future with `will`.] installed and the {who} "
         "[have=>will have|After `as soon as`, a future event is not put in the future with `will`.] learned [how to use=>how do they "
         "use|question] it",
         "After `as soon as`, future events are put in the present perfect: `has been installed` and `have learned`."),
        ("bridge study", {"who": "engineers|surveyors", "what": "bridge|tower|dam", "n": "six|eight"},
         "___, the {who} recommended a completely different design to the owners.",
         "[Having studied=>They had studied|This makes a complete sentence, which cannot be joined to the next by a comma alone.] the {what} for "
         "{n} months and [found=>find|After `having`, `studied` must be matched by the past participle `found`.] that it had [begun=>began|After "
         "`had`, the past participle `begun` is needed.] to sink",
         "`Having` is followed by two past participles, `studied` and `found`, to show what came before the recommendation."),
        ("lights before the film", {"what": "film|play|concert", "who": "guests|visitors"},
         "By the time the last of the {who} ___ and the {what} had begun.",
         "[had found=>has found|The other events are in the past, so the present perfect does not fit.] a seat, the lights [had=>have|`By the "
         "time` with a past event calls for the past perfect.] already [gone=>went|After `had`, the past participle `gone` is needed.] out",
         "All the events come before one point in the past, so the past perfect is used throughout, with the participle `gone`."),
        ("family company", {"what": "company|bakery|publishing house", "year": "1990|1984", "who": "sisters|friends|cousins"},
         "The {what}, which ___, now employs people in nine countries.",
         "[was=>has been|`In {year}` is a finished time, so the simple past is needed.] founded in {year} by two {who} and [has been=>is|`Ever "
         "since` covers a time up to now, so the present perfect is needed.] [growing=>grown|The {what} itself grows, so the active -ing form is "
         "needed.] ever since",
         "`In {year}` calls for the simple past, but `ever since` calls for the present perfect."),
    )),
)

PRONOUNS = (
    Group("pronouns", "Easy", "Form of the pronoun after a verb or beside a noun", (
        ("thanks for help", {"who": "coach|teacher|conductor", "name": "Nina|Oleg|Fatima", "what": "chairs|lights|posters"},
         "The {who} thanked ___ with the {what}.",
         "{name} and [me=>I|The pronoun is an object of `thanked`, and `I` is the subject form.] [for=>of|`Thank` someone is followed by "
         "`for`.//to|`Thank` someone is followed by `for`.] helping",
         "The pronoun is an object of `thanked`, so the object form `me` is needed."),
        ("injured paw", {"what": "cat|fox|dog", "where": "gate|fence|wall"},
         "The {what} hurt ___ over the {where}.",
         "[its=>it's|its] paw when it [jumped=>jumps|`Hurt` is followed by another past event, so `jumped` is needed.//has jumped|A finished event "
         "in the past takes the simple past.]",
         "The possessive form of `it` is `its`, without an apostrophe."),
        ("kind doctor", {"who": "doctor|nurse|dentist", "a": "kind|patient|helpful"},
         "The {who} ___ was very {a}.",
         "[who=>which|people] [treated=>has treated|`Last week` is a finished time, so the simple past is needed.//was treated|The {who} gave the "
         "treatment, "
         "so the active form is needed.] us last week",
         "A person is referred to with `who`, and `last week` calls for the simple past."),
        ("late arrivals", {"where": "stand at the back|wait outside|sit on the stairs"},
         "___ late had to {where}.",
         "[Those=>Them|`Them` is an object form and cannot begin the subject of a sentence.] [who=>which|people] [arrived=>were arrived|`Arrive` "
         "has no object, so it cannot be passive.]",
         "`Those who` means `the people who`."),
        ("machine labels", {"what": "machine|locker|computer", "thing": "label|number|code"},
         "Every {what} in the building ___ {thing}.",
         "[has=>have|`Every {what}` is singular, so the verb is `has`.] [its=>their|`Every {what}` is singular and names a thing, so the "
         "possessive is `its`.//it's|its] own",
         "`Every {what}` is singular, so both `has` and `its` are singular."),
    )),
    Group("pronouns", "Medium", "Case, possessives and clear reference, with a second mistake to avoid", (
        ("no disagreement", {"who": "brother|sister|business partner", "what": "boat|cottage|shop"},
         "There has never been any disagreement ___ the {what}.",
         "between my {who} and [me=>I|After the preposition `between`, the object form `me` is needed.] about [who=>which|people] [owns=>own|`Who` "
         "is singular here, so the verb is `owns`.]",
         "`Between` is a preposition, so the object form `me` is needed."),
        ("voice on the radio", {"who": "singer|actor|storyteller"},
         "The {who} ___ has cancelled the tour.",
         "[whose=>who's|whose] voice we often [hear=>hear it|`Whose voice` is already the object of `hear`, so `it` must not be added.//are "
         "hearing|`Often` calls for the simple present.] [on=>in|The fixed phrase is `on the radio`.] the radio",
         "`Whose` shows possession and joins the two clauses."),
        ("passwords", {"what": "computer|locker|office", "thing": "password|key|code"},
         "Every {what} in the two buildings ___ at night.",
         "[has=>have|`Every {what}` is singular, so the verb is `has`.] [its=>their|`Every {what}` is singular and names a thing, so the "
         "possessive is `its`.] own {thing} and [is=>are|The subject is still the singular `every {what}`.] locked",
         "`Every {what}` is singular, so both `has` and `its` are singular."),
        ("falling lamp", {"a,b": "lamp/table|clock/piano|picture/vase"},
         "When the {a} fell on the {b}, ___.",
         "[the {b}=>it|`It` could mean the {a} or the {b}, so the reader cannot tell which one is meant.] [was cracked=>has cracked|`Fell` places "
         "the event in the past, so the present perfect does not fit.] and [had to=>must|`Must` does not go with a past event; its past is `had "
         "to`.] be replaced",
         "Two things could have been damaged, so the noun must be repeated to show which one is meant."),
        ("early start", {"where": "summit|lighthouse|far beach", "when": "dawn|first light"},
         "If you want to reach the {where} by noon, ___.",
         "[you=>one|The sentence begins with `you`, and must not change to `one` halfway.] should leave [before=>until|`Until` is for something "
         "that goes on; leaving happens once.] {when} and [take=>taking|`Should leave` must be matched by the plain verb `take`.] water",
         "The sentence begins with `you` and must go on with `you`."),
    )),
    Group("pronouns", "Hard", "Pronouns that join clauses or need one clear noun, in longer sentences", (
        ("water tanks", {"who": "architect|engineer|surveyor", "whom": "partner|brother|sister", "what": "house|barn"},
         "After a long discussion, the {who} agreed with my {whom} and ___ own water tank.",
         "[me=>I|After the preposition `with`, the object form `me` is needed.] that every {what} that [was=>were|`That` stands for the singular "
         "`every {what}`, so the verb is `was`.] built there needed [its=>their|`Every {what}` is singular and names a thing, so the possessive is "
         "`its`.]",
         "`With` takes the object form `me`, and the singular `every {what}` takes `was` and `its`."),
        ("village without shops", {"what": "village|suburb|valley", "who": "residents|workers"},
         "The {what}, ___, has neither a shop nor a school of its own.",
         "most of [whose=>which|`Which` cannot show possession before a noun.//who's|whose] {who} [travel=>travels|The subject is the plural "
         "`{who}`.] to the city every day and [return=>returns|The subject is still the plural `{who}`.//returning|`Travel` must be matched by a "
         "verb of the same form.] at night",
         "`Whose` shows possession and joins the clause, and both verbs agree with the plural `{who}`."),
        ("morning walkers", {"what": "study|survey|article", "a": "slept better|ate less|felt calmer"},
         "The {what} compared people who take a short walk every morning with ___ in general.",
         "[those=>them|Before a clause with `who`, the word is `those`, not `them`.] who [do not=>does not|`Those who` is plural, so the verb is "
         "`do`.] and found that [the walkers=>they|`They` could mean either group, so the reader cannot tell which one is meant.] {a}",
         "`Those` stands for `people`, and the noun `walkers` is needed because two groups have been named."),
        ("clock and piano", {"b": "piano|sideboard|bookcase"},
         "When the clock fell from the wall onto the {b}, ___, so we had to take both of them to be repaired.",
         "the {b} was [badly=>bad|The word describes `scratched`, so the adverb is needed.] scratched and the clock [lost=>has lost|`Fell` places "
         "the event in the past, so the present perfect does not fit.] one of [its=>it's|its] hands",
         "An adverb describes `scratched`, both verbs are in the simple past, and the possessive of `it` is `its`."),
        ("noise and rent", {"a,b": "noise from the street/rent|damp in the walls/size of the "
        "rooms", "who": "sister|cousin|friend", "what": "home|part of town"},
         "It was the {a}, rather than the {b}, ___ for another {what}.",
         "[that=>what|`What` cannot refer back to a noun; `it was ... that` is the pattern needed.] finally made my {who} and [me=>I|The pronoun "
         "is an object of `made`, so the object form `me` is needed.] [look=>to look|After `make` and a person, the plain verb follows without "
         "`to`.]",
         "`It was ... that` picks out the cause, and `made` takes an object, `me`, and the plain verb `look`."),
    )),
)

PARALLELISM = (
    Group("parallelism", "Easy", "The last item in a list of three", (
        ("writing course", {"a": "write clearly|listen carefully", "b": "speak in public|give clear reasons"},
         "The course teaches students to {a}, to {b} and ___ in groups.",
         "[to work=>working|The first two items are `to` with a verb, so the -ing form does not match them.//they work|The first two items are "
         "`to` with a verb, so a whole clause does not match them.//how to work|The first two items are `to` with a verb, without a question "
         "word.//to working|After `to` in this list, the plain verb is needed.]",
         "Items in a list take the same form; the first two are `to` with a verb, so the third is as well."),
        ("weekend hobbies", {"name": "Sofia|Hamid|Ewa", "a": "hiking|cooking|singing", "b": "swimming|painting|dancing"},
         "{name} enjoys {a}, {b} and ___.",
         "[riding=>to ride|The first two items are -ing forms, so `to ride` does not match them.//rides|The first two items are -ing forms, so a "
         "finite verb does not match them.//ride|The first two items are -ing forms, so the plain verb does not match them.] horses [on=>in|`On` "
         "is used with days of the week.] Sundays",
         "Items in a list take the same form; the first two are -ing forms, so the third is `riding`."),
        ("new office", {"what": "office|classroom|clinic", "a": "bright|warm", "b": "quiet|clean"},
         "The new {what} is {a}, {b} and ___.",
         "[easy=>it is easy|The first two items are adjectives, so a whole clause does not match them.//easily|The first two items are adjectives, "
         "so an adverb does not match them.] [to reach=>reaching|`Easy` is followed by `to` and the plain verb.//for reaching|`Easy` is followed "
         "by `to` and the plain verb.] by bus",
         "Items in a list take the same form; the first two are adjectives, so the third is `easy`."),
        ("before leaving", {"a": "heater|projector|lights", "b": "windows|curtains"},
         "Before you leave, please close the {b}, turn off the {a} and ___ the door.",
         "[lock=>locking|The first two items are instructions, so the -ing form does not match them.//to lock|The first two items have no `to`, so "
         "the third must not have it.//you should lock|The first two items are instructions, so a whole clause does not match them.//locked|The "
         "first two items are instructions, so a past form does not match them.]",
         "Items in a list take the same form; the first two are instructions, so the third is `lock`."),
        ("goalkeeper's fall", {"who": "goalkeeper|captain", "part": "knee|shoulder|wrist"},
         "The {who} slipped, dropped the ball and ___ a {part}.",
         "[injured=>injuring|The first two verbs are in the simple past, so the -ing form does not match them.//has injured|The first two verbs "
         "are in the simple past, so the present perfect does not match them.//injures|The first two verbs are in the simple past, so the present "
         "does not match them.//was injuring|The first two verbs are in the simple past, so the past continuous does not match them.]",
         "Items in a list take the same form; the first two are in the simple past, so the third is `injured`."),
    )),
    Group("parallelism", "Medium", "Matching forms after pairs of joining words and in comparisons", (
        ("simpler timetable", {"what": "timetable|system|ticket machine"},
         "The new {what} ___.",
         "is not only simpler [but also=>and also|butalso] [more reliable=>more reliably|After `not only` comes an adjective, so an adverb does "
         "not match it.//it is more reliable|After `not only` comes an adjective, so a whole clause does not match it.]",
         "`Not only` is paired with `but also`, and the same form, here an adjective, follows each of them."),
        ("parcel choice", {"what": "parcel|cake|bicycle", "when": "today|after work|on Saturday"},
         "You can either ___ delivered.",
         "collect the {what} {when} [or=>and|`Either` is paired with `or`, not with `and`.//nor|`Either` is paired with `or`; `nor` goes with "
         "`neither`.] [have=>having|After `either` comes a plain verb, so the -ing form does not match it.//to have|After `either` comes a plain "
         "verb without `to`, so `to have` does not match it.] it",
         "`Either` is paired with `or`, and the same form, here the plain verb, follows each of them."),
        ("repair or replace", {"what": "washing machine|bicycle|sewing machine", "a": "cheaper|quicker"},
         "It is often ___ it.",
         "[{a}=>more {a}|double] to repair a {what} [than=>then|than] [to replace=>replacing|`To repair` must be compared with the same form, `to "
         "replace`.]",
         "The two things compared take the same form, so `to repair` is matched by `to replace`."),
        ("prize cake", {"what": "cake|bread|soup", "who": "judges|customers"},
         "The {who} praised the {what} ___.",
         "for [its=>it's|its] lightness, its simplicity and [its unusual taste=>because it tasted unusual|The first two items are nouns with "
         "`its`, so a clause does not match them.//it tasted unusual|The first two items are nouns with `its`, so a clause does not match "
         "them.//tasting unusual|The first two items are nouns with `its`, so an -ing form does not match them.//it's unusual taste|its]",
         "Items in a list take the same form; the first two are nouns with `its`, so the third is as well."),
        ("scholarship", {"what": "scholarship|grant|prize", "a,b": "lessons/books|journey/clothes|training/tools"},
         "The {what} covers ___.",
         "both the {a} [and=>as well as|`Both` is paired with `and`, not with `as well as`.//or|`Both` is paired with `and`, not with `or`.] the "
         "{b} [that=>what|`What` cannot refer back to a noun such as `{b}`.] students [need=>needs|The subject is the plural `students`.]",
         "`Both` is always paired with `and`."),
    )),
    Group("parallelism", "Hard", "Matching parts joined with a comparison or with further verbs", (
        ("bridge repairs", {"who": "inspector|engineer|architect", "what": "bridge|station|stairway"},
         "According to the {who} who visited us last week, repairing the old {what} would be ___.",
         "not only safer [but also=>and also|butalso] far [cheaper=>more cheaper|double] than [building=>to build|The first thing compared is "
         "`repairing`, so the second must be `building`.] a new one",
         "`Not only` is paired with `but also`, and `repairing` must be compared with the same form, `building`."),
        ("aims of a plan", {"who": "city|island|university", "a": "to save energy, to plant trees|to cut noise, to recycle water"},
         "The {who}'s latest plan, which was published last week, has three aims: ___ in the past.",
         "{a} and [to build=>building|The first two aims are `to` with a verb, so the -ing form does not match them.] [fewer=>less|fewer] roads "
         "[than=>as|A comparative is followed by `than`, not by `as`.]",
         "The three aims take the same form, `to` with a verb, and roads can be counted, so `fewer ... than` is needed."),
        ("cancelled concert", {"who": "pianist|violinist|guitarist", "how": "badly|slowly"},
         "The concert was cancelled not because tickets had sold {how} ___.",
         "but [because=>because of|`Because of` is followed by a noun, not by a clause.] the {who} had [broken=>broke|After `had`, the past "
         "participle `broken` is needed.] a finger and [was=>being|`Had broken` must be matched by another finite verb.] unable to play",
         "`Not because` is matched by `but because`, which is followed by a clause with two finite verbs."),
        ("food survey", {"who": "families|students|office workers", "when": "at home|for friends"},
         "The survey asked {who} how often they cooked {when}, ___.",
         "what [they usually ate=>did they usually eat|question] and how much [they spent=>did they spend|question//spending|The clause needs a "
         "subject and a finite verb.] on food",
         "All three items are indirect questions, which have the word order of a statement."),
        ("learning a game", {"what": "chess|bridge|backgammon", "time": "an afternoon|an evening"},
         "Learning the rules of {what}, which takes no more than {time} for most people, ___.",
         "[is=>are|The subject is `learning`, which is singular, not `rules` or `people`.] far easier than [learning=>to learn|The first thing "
         "compared is `learning`, so the second must have the same form.] to play [well=>good|The word describes how someone plays, so the adverb "
         "`well` is needed.]",
         "`Learning the rules` is singular and must be compared with the same form, `learning to play`."),
    )),
)

MODIFIERS = (
    Group("modifiers", "Easy", "An opening phrase and the person or thing it describes", (
        ("windmill on a walk", {"where": "valley|village|fields", "what": "windmill|bridge|tower"},
         "Walking through the {where}, ___.", "we saw the old {what}",
         "The opening phrase describes the people who were walking, so they must be the subject: `we`.", (
             "the old {what} was seen|This says that the {what} was walking through the {where}.",
             "the old {what} caught our attention|This says that the {what} was walking through the {where}.",
             "the sight of the old {what} surprised us|The subject is `the sight`, which cannot walk.",
             "there was the old {what}|No walker is named, so the opening phrase has nobody to describe.",
             "we seeing the old {what}|The main clause needs a finite verb.")),
        ("car in the garden", {"with": "rust|ivy|moss", "what": "car|truck|tractor"},
         "Covered in {with}, ___.", "the {what} would not start",
         "The opening phrase describes the {what}, so the {what} must be the subject.", (
             "we could not start the {what}|This says that we, not the {what}, were covered in {with}.",
             "nobody could start the {what}|The opening phrase would describe `nobody`, not the {what}.",
             "it was impossible to start the {what}|`It` does not mean the {what} here, so the opening phrase describes nothing.",
             "starting the {what} was impossible|This says that `starting` was covered in {with}.",
             "the {what} refusing to start|The main clause needs a finite verb.")),
        ("tired visitors", {"what": "journey|climb|game", "who": "visitors|hikers|players"},
         "Tired after the long {what}, ___.", "the {who} went straight to bed",
         "The opening phrase describes the {who}, so they must be the subject.", (
             "bed was all the {who} wanted|This says that the bed was tired.",
             "the {who}' only wish was bed|The subject is `wish`, which cannot be tired.",
             "it was time for the {who} to go to bed|`It` is not a person, so the opening phrase describes nobody.",
             "the {who} going straight to bed|The main clause needs a finite verb.",
             "going to bed was all the {who} wanted|The subject is `going to bed`, which cannot be tired.")),
        ("old map", {"year": "1890|1765", "it": "island|fishing village|fort"},
         "Printed in {year}, ___.", "the map shows a small {it}",
         "The opening phrase describes the map, so the map must be the subject.", (
             "a small {it} is shown on the map|This says that the {it}, not the map, was printed in {year}.",
             "you can see a small {it} on the map|This says that you were printed in {year}.",
             "we found a small {it} on the map|This says that we were printed in {year}.",
             "the map show a small {it}|The subject `map` is singular, so the verb is `shows`.",
             "there is a small {it} on the map|`There` is not the map, so the opening phrase describes nothing.")),
        ("mistake in a letter", {"what": "letter|contract|article", "name": "Omar|Greta|Wei"},
         "Reading the {what} again, ___.", "{name} noticed a mistake",
         "The opening phrase describes the reader, so the reader must be the subject.", (
             "a mistake was noticed by {name}|This says that the mistake was reading the {what}.",
             "a mistake became clear to {name}|This says that the mistake was reading the {what}.",
             "{name}'s attention was caught by a mistake|The subject is `attention`, which cannot read.",
             "{name} noticing a mistake|Without a finite verb, the words do not form a complete sentence.",
             "there was a mistake that {name} noticed|The reader is not the subject, so the opening phrase describes nobody.")),
    )),
    Group("modifiers", "Medium", "Opening phrases with a hidden subject, and versions that mend this but break something else", (
        ("report to the printer", {"what": "report|brochure|novel", "who": "researchers|editors|sisters"},
         "After finishing the {what}, ___.", "the {who} sent it straight to the printer",
         "The people who finished the {what} must be the subject of the main clause.", (
             "it was sent straight to the printer|This says that the {what} finished itself.",
             "the {what} went straight to the printer|This says that the {what} finished itself.",
             "the {who} sending it straight to the printer|The main clause needs a finite verb.",
             "the {who} has sent it straight to the printer|The subject is the plural `{who}`.",
             "the {who}' next step was the printer|The subject is `step`, which cannot finish a {what}.")),
        ("old computer", {"n": "four|five|six", "what": "computer|scanner|telephone"},
         "Although only {n} years old, ___.", "the {what} already needs to be replaced",
         "The opening words describe the {what}, so the {what} must be the subject.", (
             "we already need to replace the {what}|This says that we are only {n} years old.",
             "replacing the {what} is already necessary|The subject is `replacing`, which has no age.",
             "the {what} already need to be replaced|The subject is the singular `{what}`, so the verb is `needs`.",
             "but the {what} already needs to be replaced|`Although` already shows the contrast, so `but` must not be added.",
             "it is already necessary to replace the {what}|`It` does not mean the {what} here, so the opening words describe nothing.")),
        ("hidden key", {"where": "behind the wardrobe|under a loose board", "what": "key|ring|map"},
         "Hidden {where}, ___.", "the {what} was not found for many years",
         "The opening phrase describes the {what}, so the {what} must be the subject.", (
             "nobody found the {what} for many years|The opening phrase would describe `nobody`, not the {what}.",
             "the family did not find the {what} for many years|This says that the family was hidden.",
             "the {what} was not found since many years|A length of time takes `for`; `since` goes with a starting point.",
             "the {what} were not found for many years|The subject is the singular `{what}`, not `years`.",
             "many years passed before the {what} was found|This says that the years were hidden.")),
        ("house of red stone", {"of": "red stone|blue tiles|glass and steel", "what": "house|school|station"},
         "Built of {of}, ___.", "the {what} is easier to find than the others",
         "The opening phrase describes the {what}, so the {what} must be the subject.", (
             "visitors find the {what} more easily than the others|This says that the visitors are built of {of}.",
             "finding the {what} is easier than finding the others|The subject is `finding`, which cannot be built of anything.",
             "the {what} is more easier to find than the others|`Easier` is already a comparative, so `more` must not be added.",
             "the {what} is easier to find then the others|`Then` refers to time; a comparison needs `than`.",
             "nobody can miss the {what} among the others|The opening phrase would describe `nobody`, not the {what}.")),
        ("composer and the sea", {"where": "fishing village", "who": "composer|painter|poet"},
         "Born in a small {where}, ___.", "the {who} never forgot the sound of the sea",
         "The opening phrase describes the {who}, so the {who} must be the subject.", (
             "the sound of the sea never left the {who}|This says that the sound was born in a village.",
             "the {who}'s work is full of the sound of the sea|The subject is `work`, but it was the {who} who was born there.",
             "the {who} never forgetting the sound of the sea|The main clause needs a finite verb.",
             "the {who} never forgot about the sea and it's sound|`It's` means `it is` or `it has`; the possessive is `its`.",
             "the sea was always important to the {who}|This says that the sea was born in a village.")),
    )),
    Group("modifiers", "Hard", "Long opening phrases; some versions name the right subject but break agreement, tense or comparison", (
        ("tunnel under the rivers", {"n": "nine|seven", "what": "tunnel|railway line|pipeline"},
         "Completed after nearly {n} years of difficult and often dangerous work, ___ in June.",
         "the {what} beneath the two rivers was finally opened",
         "The opening phrase describes the {what}, so the {what} must be the subject, and the verb is singular.", (
             "the {what} beneath the two rivers were finally opened|The subject is the singular `{what}`, not `rivers`.",
             "the engineers finally opened the {what} beneath the two rivers|This says that the engineers, not the {what}, were completed.",
             "the opening of the {what} beneath the two rivers was finally celebrated|This says that the opening took {n} years to complete.",
             "the {what} beneath the two rivers finally being opened|The main clause needs a finite verb.",
             "there was finally a {what} beneath the two rivers|`There` cannot be completed, so the opening phrase describes nothing.")),
        ("ship's bell", {"n": "two|three", "what": "bell and anchor|clock and compass"},
         "Having been lost at sea for more than {n} centuries, ___ in the town museum.",
         "the ship's {what} are now on display",
         "The opening phrase describes the two lost objects, so they must be the subject, and the verb is plural.", (
             "the ship's {what} is now on display|Two things joined by `and` make a plural subject, so the verb is `are`.",
             "visitors can now see the ship's {what}|This says that the visitors were lost at sea.",
             "the curators now have the ship's {what} on display|This says that the curators were lost at sea.",
             "the ship's {what} now being on display|The main clause needs a finite verb.",
             "it is now possible to see the ship's {what}|`It` does not mean the lost objects, so the opening phrase describes nothing.")),
        ("violins in the attic", {"where": "attic|cellar|barn", "who": "twins|cousins|sisters", "what": "violins|letters|swords"},
         "While clearing out the {where} of the house they had just bought, ___ behind a pile of old newspapers.",
         "the {who} found two {what} that had been hidden",
         "The people who were clearing out the {where} must be the subject, and the hiding came before the finding.", (
             "two {what} were found that had been hidden|This says that the {what} were clearing out the {where}.",
             "two {what} that had been hidden were found by the {who}|The subject is `{what}`, but it was the {who} who were clearing out the "
             "{where}.",
             "the {who} found two {what} that has been hidden|`That` stands for the plural `{what}`, and the hiding came before a past event.",
             "the {who} finding two {what} that had been hidden|The main clause needs a finite verb.",
             "the {who}' attention was drawn to two {what} hidden|The subject is `attention`, which cannot clear out anything.")),
        ("town of painters", {"who": "painters|photographers"},
         "Known for its quiet streets, its mild winters and its excellent light, ___ in the region.",
         "the town attracts more {who} than any other",
         "The opening phrase describes the town, so the town must be the subject, and it is compared with the other towns.", (
             "more {who} are attracted to the town than to any other|This says that the {who} are known for quiet streets.",
             "{who} visit the town more often than any other|This says that the {who} are known for quiet streets.",
             "the town attracts more {who} than any|The town is itself in the region and cannot attract more than itself, so `other` is needed.",
             "the town attract more {who} than any other|The subject is the singular `town`, so the verb is `attracts`.",
             "the town attracts more {who} as any other|A comparative is followed by `than`, not by `as`.")),
        ("letters in the cave", {"what": "letters|tablets|scrolls", "n": "decades|centuries"},
         "Written in a language that nobody at the university could read, ___ for {n}.",
         "the {what} found in the cave puzzled scholars",
         "The opening phrase describes the {what}, so the {what} must be the subject.", (
             "scholars were puzzled by the {what} found in the cave|This says that the scholars were written in a strange language.",
             "the cave where the {what} were found puzzled scholars|The subject is `the cave`, which was not written.",
             "the {what} founded in the cave puzzled scholars|`Founded` means `established`; the past participle of `find` is `found`.",
             "the {what} found in the cave puzzling scholars|The main clause needs a finite verb.",
             "scholars studied the {what} that were found in the cave|This says that the scholars were written in a strange language.")),
    )),
)

COMPARISONS = (
    Group("comparisons", "Easy", "Forms of the comparative and superlative", (
        ("light suitcase", {"what": "suitcase|laptop|tent"},
         "This {what} is ___ the old one.",
         "[much=>more|double//very|`Very` cannot strengthen a comparative; `much` can.] lighter [than=>then|than//as|A comparative is followed by "
         "`than`, not by `as`.]",
         "`Lighter` is the comparative of `light`; `much` strengthens it, and `than` follows it."),
        ("best novel", {"what": "novel|article|story"},
         "This is ___ I have ever read.",
         "[the most=>the more|One out of all is picked out with the superlative, not the comparative.//most|A superlative that picks out one thing "
         "needs `the`.] [interesting=>interested|`Interested` describes a person's feeling; the {what} is `interesting`.] {what}",
         "One out of all is picked out with the superlative, `the most interesting`."),
        ("two kitchens", {"what": "kitchen|garden|office"},
         "Our {what} is almost ___ yours.",
         "[as large=>so large|An equal comparison begins with `as`; `so` is used only after `not`.] [as=>than|A comparison that begins with `as` "
         "continues with `as`.//like|A comparison that begins with `as` continues with `as`.]",
         "An equal comparison is made with `as`, the plain adjective, and `as`."),
        ("two classes", {"who": "students|beginners|adults", "a": "class|course|choir"},
         "There are ___ in the other.",
         "[fewer=>less|fewer//few|`Than` needs a comparative before it, not the plain word `few`.] {who} in this {a} [than=>then|than//as|A "
         "comparative is followed by `than`, not by `as`.]",
         "People can be counted, so `fewer` is used, and `than` follows it."),
        ("best lamp", {"what": "lamps|bulbs|lanterns", "n": "four|five|six"},
         "Of the {n} {what} we tried, this one ___ the least power.",
         "gives the [best=>better|One out of {n} is picked out with the superlative, not the comparative.//most best|`Best` is already a "
         "superlative, so `most` must not be added.] light and [uses=>use|The subject is the singular `this one`.//using|`Gives` must be matched "
         "by a verb of the same form.]",
         "One out of more than two is picked out with the superlative, `the best`."),
    )),
    Group("comparisons", "Medium", "Complete comparisons, with a second mistake to avoid", (
        ("coast and mountains", {"what": "climate|soil", "a": "warmer|drier"},
         "The {what} of the coast ___.",
         "is [much=>more|double] {a} [than=>then|than] [that of the mountains=>the mountains|The {what} must be compared with another {what}, not "
         "with the mountains themselves.//those of the mountains|`Those` is plural, but `{what}` is singular.]",
         "The {what} of one place is compared with the {what} of another, and `that` stands for the singular noun."),
        ("bread in the oven", {"what": "bread|pie|pizza"},
         "The longer the {what} bakes, ___.",
         "the [harder=>hardest|Both parts of the pattern `the ..., the ...` take a comparative, not a superlative.] and [darker=>more "
         "darker|double//dark|Both words must be comparatives in the pattern `the ..., the ...`.] the crust [becomes=>become|The subject is the "
         "singular `crust`.]",
         "In the pattern `the ..., the ...`, each part begins with `the` and a comparative."),
        ("new tunnel", {"what": "tunnel|bridge|platform"},
         "The new {what} is ___.",
         "twice as long [as=>than|A comparison that begins with `as` continues with `as`.] the old one and [much=>very|`Very` cannot strengthen a "
         "comparative; `much` can.] [wider=>more wider|double]",
         "After `twice`, the comparison is made with `as`, the plain adjective, and `as`."),
        ("tallest oak", {"what": "oak|cedar|chestnut", "place": "park|square|valley"},
         "The old {what}, the pride of the {place}, is ___.",
         "taller [than=>then|than] [any other=>any|The {what} is one of the trees there and cannot be taller than itself.//every|The {what} is one "
         "of the trees there and cannot be taller than itself.] tree that [grows=>grow|`That` stands for the singular `tree`.] there",
         "The {what} is itself a tree in the {place} and cannot be taller than itself, so `other` is needed."),
        ("cost of repairs", {"what": "repairs|tickets|materials"},
         "The {what} cost ___.",
         "three times as [much=>many|The cost is an amount, so `much` is needed.] [as=>than|A comparison that begins with `as` continues with "
         "`as`.] we [had expected=>have expected|The expectation came before a past event, so the past perfect is needed.]",
         "Money is an amount, so `much` is used, and the pattern is `as much as`."),
    )),
    Group("comparisons", "Hard", "Comparing like with like in longer sentences with other traps", (
        ("household bills", {"what": "water bill|heating bill|phone bill"},
         "A study of two hundred households found that the average {what} of families with children ___ alone.",
         "is [much=>more|double] higher than [that of people=>people|A bill must be compared with another bill, not with people.//those of "
         "people|`Those` is plural, but `{what}` is singular.] who [live=>lives|`Who` stands for the plural `people`.]",
         "One bill must be compared with another, and `that` stands for the singular noun `{what}`."),
        ("new medicine", {"who": "doctor|pharmacist|nurse", "what": "medicine|cream|treatment"},
         "The {who} assured us that the new {what} ___, although it costs only half as much.",
         "is [as safe as=>as safe|The first comparison is incomplete without the second `as`.//as safe than|A comparison that begins with `as` "
         "continues with `as`.], if not safer than, the one that most patients [take=>takes|The subject is the plural `patients`.]",
         "Two comparisons are joined, and each must be complete: `as safe as` and `safer than`."),
        ("fastest ship", {"name": "Rosalind|Kestrel|Northern Star", "what": "ferry|ship"},
         "The {name}, which joined the company's fleet only last year, ___ fuel.",
         "is faster than [any other=>any|The {name} is itself in the fleet and cannot be faster than itself.] {what} in the fleet and "
         "[uses=>use|The subject is still the singular `the {name}`.] far [less=>fewer|`Fewer` is used with things that can be counted; fuel is an "
         "amount.]",
         "The {name} is itself part of the fleet, so it is compared with `any other` {what}, and fuel takes `less`."),
        ("long meetings", {"what": "meeting|class|lesson"},
         "In our experience, the longer a {what} lasts, ___, so we always try to finish within an hour.",
         "the [less=>least|The pattern `the longer ..., the ...` needs a comparative, not a superlative.] attention people pay and the "
         "[more=>most|The pattern `the longer ..., the ...` needs a comparative, not a superlative.] mistakes [they make=>do they make|This is not "
         "a question, so the subject comes before the verb.]",
         "In the pattern `the longer ..., the ...`, every part takes a comparative and the word order of a statement."),
        ("island winters", {"what": "winters|nights", "why": "many older people move there|the beaches are never empty"},
         "The {what} on the island are ___ for weeks, and for that reason {why}.",
         "not nearly as cold [as=>than|A comparison that begins with `as` continues with `as`.] [those=>that|`That` is singular, but `{what}` is "
         "plural.] on the mainland, [where=>which|The clause that follows is complete and refers to a place, so `where` is needed.] the rivers "
         "freeze",
         "`Those` stands for the plural `{what}`, and the pattern is `as cold as`."),
    )),
)

GROUPS = (*AGREEMENT, *TENSE, *PRONOUNS, *PARALLELISM, *MODIFIERS, *COMPARISONS)
