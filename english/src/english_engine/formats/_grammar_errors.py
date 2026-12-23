"""The sentences behind error identification. The notation is explained in _grammar.py and error_identification.py.

Each frame: name, slots, sentence, anchor (words outside the underlining that prove the mistake), rule.
Left out on purpose, because careful writers or British and American usage disagree about them: collective nouns, "data",
"none", who/whom, singular "they", "different to/than", "than me/I", "like" as a conjunction, "if I was", comma before "that".
"""
from __future__ import annotations

from ._grammar import Group

AGREEMENT = (
    Group("agreement", "Easy", "Verb close to a subject of the other number", (
        ("keys", {"door": "front gate|side gate|cellar door", "place": "office|kitchen|main hall"},
         "The {key~keys} to the {door} [!{is~are}=>{is^are}] [kept|`Kept` is the past participle, which the passive needs.] in the {place}, and "
         "visitors [may borrow|`May` is followed by the plain form `borrow`.] {it~them} [only|`Only` stands next to the words it limits, `with "
         "permission`.] [with|`With permission` is the usual phrase.] permission.",
         "The {key~keys} to", "The subject is `{key~keys}`, which is {singular~plural}, so the verb is `{is~are}`."),
        ("free desk", {"spot": "window|entrance|printer", "who": "intern|trainee|analyst"},
         "[At the moment|`At the moment` goes with the present tense.] there [!{is~are}=>{is^are}] {a free desk~three free desks} [near|`Near` "
         "is a preposition and needs no `to`.] the {spot}, [so|`So` introduces the result.] the new {who} [can start|`Can` is followed by the "
         "plain form `start`.] work [immediately|`Immediately` is an adverb describing `start`.].",
         "{a free desk~three free desks}", "After `there`, the verb agrees with the noun that follows, `{desk~desks}`, so it is `{is~are}`."),
        ("website information", {"noun": "information|advice|guidance", "who": "customers|patients|new members"},
         "The {noun} [on|`On` is the usual preposition with `website`.] our website [!is=>are] [checked|`Checked` is the past participle, which "
         "the passive needs.] [every|`Every` is followed by a singular noun, `morning`.] morning, so {who} [rarely|`Rarely` is an adverb of "
         "frequency and stands before the verb.] need [to call|`Need` is followed by `to` and the plain verb.] the help desk.",
         "The {noun}", "`{noun}` cannot be counted and is singular, so the verb is `is`."),
        ("timetable for everyone", {"paper": "timetable|floor plan|price list", "day": "Monday|Thursday"},
         "Everyone in the two offices [!has=>have] [received|`Received` is the past participle needed after `has`.] [a copy of|`A copy of` is "
         "the usual phrase.] the [revised|`Revised` is a participle used as an adjective.] {paper}, [which|`Which` refers to a thing.] takes "
         "effect [on|`On` is used with days of the week.] {day}.",
         "Everyone", "`Everyone` is singular, so the verb is `has`."),
        ("clinic nurses", {"who,whom": "{nurse~nurses}/patients|{dentist~dentists}/patients|{baker~bakers}/customers",
                          "hour": "six|seven"},
         "The {who} at the end of our street [usually|`Usually` is an adverb of frequency and stands before the verb.] "
         "[!{begins~begin}=>{begins^begin}] work [at|`At` is used with clock times.] {hour}, [although|`Although` introduces a contrast.] the "
         "first {whom} [do not arrive|`Do not` agrees with the plural noun before it.] [until|`Until` marks the end of the waiting time.] eight.",
         "The {who}", "The subject `{who}` is {singular~plural}, so the verb is `{begins~begin}`."),
        ("learning skills", {"skills": "chess openings|dance steps|computer languages|card games"},
         "Learning {skills} [!takes=>take] time, [but|`But` introduces the contrast.] [regular|`Regular` is an adjective describing `practice`.] "
         "practice [makes|`Makes` agrees with the singular noun `practice`.] progress [much|`Much` can strengthen a comparative such as "
         "`easier`.] [easier|`Easier` is the correct comparative of `easy`.].",
         "Learning {skills}", "The subject is the activity `learning`, not `{skills}`, and an activity is singular, so the verb is `takes`."),
    )),
    Group("agreement", "Medium", "A phrase with another number between subject and verb", (
        ("flood reports", {"thing": "recent floods|storm repairs|water samples", "when": "On Monday|Last week|In May"},
         "{when} the {report~reports} on the {thing} [!{was~were}=>{was^were}] [published|`Published` is the past participle, which the passive "
         "needs.] [online|`Online` is an adverb saying where.], [where|`Where` refers to a place, here a place online.] [anyone|`Anyone` suits a "
         "statement about all people.] can read {it~them} [free of charge|`Free of charge` is a fixed phrase.].",
         "the {report~reports} on", "The subject is `{report~reports}`, not the noun next to the verb, so the verb is `{was~were}`."),
        ("bridge inspections", {"n": "four|five|six", "thing,over": "bridges/across the river|cranes/beside the river|lifeboats/along the coast"},
         "Each of the {n} {thing} {over} [!is=>are] [inspected|`Inspected` is the past participle, which the passive needs.] [twice|`Twice a "
         "year` is the usual phrase.] a year [by|`By` names the person who does the action in the passive.] an engineer [who|`Who` refers to a "
         "person.] [reports|`Reports` agrees with the singular noun `engineer`.] to the owners.",
         "Each of the", "The subject is `each`, which is singular, whatever noun follows `of`, so the verb is `is`."),
        ("rising numbers", {"who,what": "volunteers at the food bank/food bank|visitors to the sculpture park/park|members of the rowing "
                                        "club/club|students at the music school/school"},
         "The number of {who} [!has=>have] [risen|`Risen` is the past participle of `rise`, needed after `has`.] [steadily|`Steadily` is an "
         "adverb describing the verb.] [since|`Since` marks the starting point and goes with the present perfect.] the {what} [opened|`Opened` "
         "is the simple past for a finished event at a known time.] [in|`In` is used with years.] 2019.",
         "The number of", "The subject is `the number`, which is singular, so the verb is `has`."),
        ("manager at the fair", {"who": "manager|designer|chief buyer", "with": "along with|together with|as well as",
                                 "city": "Lisbon|Osaka|Nairobi"},
         "The {who}, {with} two assistants, [!is=>are] [attending|`Attending` takes a direct object, without `to`.] a trade fair [in|`In` is "
         "used with cities.] {city} and [will return|`Will return` fits the future time given.] [on|`On` is used with days of the week.] Friday.",
         "The {who}, {with} two assistants", "The words `{with} two assistants` are only an addition; the subject is `{who}`, so the verb is `is`."),
        ("noisy factory", {"who": "residents|guests at the hotel|parents", "place": "factory|sawmill|night market"},
         "A number of {who} [!have=>has] [complained|`Complained` is the past participle needed after `have`.] [about|`Complain about` is the "
         "correct combination.] the noise [from|`From` shows where the noise starts.] the {place}, [which|`Which` refers to a thing.] "
         "[operates|`Operates` agrees with the singular noun before `which`.] all night.",
         "A number of", "`A number of` means `several`, so the subject is the plural `{who}` and the verb is `have`."),
        ("cost of tickets", {"thing": "tickets|uniforms|spare parts", "who": "club|school|clinic"},
         "Because the cost of the {thing} [!has=>have] [fallen|`Fallen` is the past participle needed after `has`.] [sharply|`Sharply` is an "
         "adverb describing the verb.], the {who} [can afford|`Can` is followed by the plain form `afford`.] [to order|`Afford` is followed by "
         "`to` and the plain verb.] [more|`More` is right here because nothing is compared by name but a larger number is meant.] of them.",
         "the cost of the {thing}", "The subject is `cost`, not `{thing}`, so the verb is `has`."),
    )),
    Group("agreement", "Hard", "Turned-round word order or a long interruption", (
        ("under the warehouse", {"place": "warehouse|town hall|brewery", "what": "barrels|coal|grain"},
         "Beneath the stone floors of the old {place} [!{lies~lie}=>{lies^lie}] {a brick tunnel~two brick tunnels} [that|`That` correctly "
         "introduces a clause about a thing.] [once|`Once` means `at some time in the past`.] [carried|`Carried` is the simple past for a "
         "finished situation.] {what} [to|`To` shows the direction.] the docks.",
         "{a brick tunnel~two brick tunnels}", "The word order is turned round: the subject is `{a brick tunnel~two brick tunnels}`, which "
                                               "follows the verb, so the verb is `{lies~lie}`."),
        ("architects' proposals", {"who": "architects|engineers|planners", "what": "new library|swimming pool|bus station"},
         "The {proposal~proposals} that the two {who} [submitted|`Submitted` is the simple past for a finished event.] [for|`For` shows what the "
         "plan is meant to produce.] the {what} after months of discussion [!{has~have}=>{has^have}] [finally|`Finally` is an adverb and can "
         "stand between the two parts of the verb.] [been approved|`Been approved` completes the passive perfect.], [so|`So` introduces the "
         "result.] building work can start.",
         "The {proposal~proposals} that", "The subject is `{proposal~proposals}`; everything up to `discussion` only describes it, so the verb "
                                          "is `{has~have}`."),
        ("attic letters", {"items": "old coats|broken lamps|dusty suitcases", "who": "sailor|nurse|mapmaker"},
         "Among the {items} [stored|`Stored` is a past participle meaning `that were stored`.] [in|`In` is the usual preposition with `attic`.] "
         "the attic [!{was~were}=>{was^were}] {a letter~several letters} [written|`Written` is the past participle of `write`.] [by|`By` names "
         "the person who did the writing.] a {who} [who|`Who` refers to a person.] had spent years abroad.",
         "{a letter~several letters}", "The subject is `{a letter~several letters}`, which follows the verb, so the verb is `{was~were}`."),
        ("prize designers", {"who": "{architect~architects}|{engineer~engineers}|{designer~designers}",
                             "what": "stadium|concert hall|ferry terminal"},
         "The {who} whose drawings for the new {what} [won|`Won` is the simple past, which fits `last year`.] first prize last year "
         "[!{works~work}=>{works^work}] [for|`Work for` is the correct combination.] a small firm [that|`That` correctly introduces a clause "
         "about a thing.] [employs|`Employs` agrees with the singular noun `firm`.] [fewer than|`Fewer than` is used with things that can be "
         "counted.] twenty people.",
         "The {who} whose", "The subject is `{who}`; the clause from `whose` to `last year` only describes it, so the verb is `{works~work}`."),
        ("rare visitors", {"place": "island|vineyard|mountain village", "what": "honey|cheese|bread"},
         "Only rarely [!{does~do}=>{does^do}] {a visitor~visitors} [to|`A visitor to` a place is the correct combination.] the {place} leave "
         "[without|`Without` is followed by a noun or an -ing form.] [trying|After `without`, the -ing form is needed.] the local {what}, "
         "[which|`Which` refers to a thing.] [is|`Is` agrees with the singular noun before `which`.] famous.",
         "{a visitor~visitors}", "After `only rarely` the helping verb comes before the subject, and it agrees with `{a visitor~visitors}`, so "
                                 "it is `{does~do}`."),
        ("broken pump", {"thing": "pumps|lifting gears|boilers", "who": "tenants|nurses|kitchen staff"},
         "One of the three {thing} that serve the upper floors of the building [!has=>have] [stopped|`Stopped` is the past participle needed "
         "after `has`.] [working|`Stop working` means to work no longer.], [so|`So` introduces the result.] the {who} [must wait|`Must` is "
         "followed by the plain form `wait`.] [until|`Until` marks the end of the waiting time.] it is repaired.",
         "One of the three", "The subject is `one`, not `{thing}` or `floors`, so the verb is `has`."),
    )),
)

TENSE = (
    Group("tense", "Easy", "Verb form that a nearby word decides", (
        ("factory visit", {"when": "Last week|Last month|Yesterday", "who": "supervisor|safety officer", "place": "factory|depot"},
         "{when} our {who} [!visited=>has visited//visits] the {place} and spoke [to|`Speak to` is a correct combination.] the staff "
         "[about|`About` introduces the subject of the talk.] the [new|`New` is an adjective describing `rules`.] rules [for|`Rules for` "
         "something is a correct combination.] visitors.",
         "{when}", "`{when}` names a finished time, so the simple past `visited` is needed."),
        ("missed sign", {"who": "driver|cyclist|guide", "what": "sign|signpost|gate"},
         "[Unfortunately|`Unfortunately` is an adverb commenting on the whole sentence.], the {who} did not [!see=>saw] the {what} "
         "[because|`Because` introduces the reason.] it [was hidden|`Was hidden` is a correct passive in the past.] [by|`By` names the thing "
         "that did the hiding.] a [large|`Large` is an adjective describing `tree`.] tree.",
         "did not", "After `did not`, the plain form of the verb is needed: `see`."),
        ("three reports", {"who": "Priya|Marek|Chidi", "what": "reports|articles|songs"},
         "{who} has [!written=>wrote] three {what} [since|`Since` marks the starting point and goes with the present perfect.] January, and [all "
         "of|`All of them` is a correct phrase.] them [are|`Are` agrees with the plural `all of them`.] [available|`Available` is an adjective "
         "after `are`.] [online|`Online` is an adverb saying where.].",
         "has", "After `has`, the past participle is needed, and that of `write` is `written`."),
        ("visitor badges", {"who": "visitors|drivers|contractors", "place": "laboratory|power station|control room"},
         "[For|`For safety reasons` is the usual phrase.] safety reasons, all {who} must [!wear=>to wear//wearing] a badge [while|`While` "
         "introduces the time during which something is true.] they [are|`Are` agrees with the plural `they`.] [inside|`Inside` needs no `of` "
         "after it.] the {place}, [even|`Even if` is the usual phrase for an extreme case.] if their visit is short.",
         "must", "After `must`, the plain form of the verb is needed: `wear`."),
        ("bakers' plans", {"who": "bakers|cheesemakers|florists", "with": "farmers|suppliers|growers"},
         "The two {who} enjoy [!working=>to work] [with|`Work with` is a correct combination.] [local|`Local` is an adjective describing "
         "`{with}`.] {with} and [hope|`Hope` agrees with the plural subject.] [to expand|`Hope` is followed by `to` and the plain verb.] the "
         "business next year.",
         "enjoy", "`Enjoy` is followed by the -ing form: `working`."),
        ("alarm at work", {"who": "chefs|dancers|mechanics", "place": "kitchen|building|workshop"},
         "When the fire alarm rang, the {who} [!left=>leave//have left] the {place} [quickly|`Quickly` is an adverb describing how they moved.] "
         "and waited [in|`In` is a correct preposition with `yard`.] the yard [until|`Until` marks the end of the waiting time.] it [was|`Was` "
         "agrees with `it` and stays in the past.] safe [to return|`Safe` is followed by `to` and the plain verb.].",
         "When the fire alarm rang", "Both events happened at one finished time in the past, so `rang` is matched by `left`."),
    )),
    Group("tense", "Medium", "Tense decided by a time phrase, or a verb pattern", (
        ("railway career", {"who": "Omar|Ingrid|Mei Ling", "firm": "railway|post office|ferry company", "year": "2012|2015|2017"},
         "{who} [!has worked=>works//is working] [for|`Work for` an employer is the correct combination.] the {firm} since {year} and "
         "[knows|`Knows` is right for something true now.] [nearly|`Nearly everyone` is a correct phrase.] everyone [in|`In` is used with an "
         "office as a place of work.] the [main|`Main` is an adjective describing `office`.] office.",
         "since {year}", "`Since {year}` covers a time from the past up to now, so the present perfect `has worked` is needed."),
        ("bridge on time", {"who": "builders|contractors|engineers", "what": "bridge|tunnel|station roof", "month": "June|March"},
         "By next {month}, the {who} [!will have completed=>have completed//completed] the {what}, [which|`Which` refers to a thing.] [is|`Is` "
         "agrees with the singular noun before `which`.] [already|`Already` can stand between the two parts of the verb.] "
         "[attracting|`Attracting` completes the present continuous.] attention [from|`Attention from` people is a correct combination.] other "
         "cities.",
         "By next {month}", "`By next {month}` looks back from a point in the future, so the future perfect `will have completed` is needed."),
        ("river samples", {"what": "samples|photographs", "place": "river|lake|canal"},
         "The {what} of the {place} [this|`This` goes with the singular noun `report`.] report describes were [!taken=>took] [at|`At dawn` is "
         "the usual phrase.] dawn and sent [to|`Sent to` a place is the correct combination.] a laboratory [for|`For` shows the purpose.] "
         "[further|`Further` means `additional` here.] study.",
         "were", "The passive needs the past participle after `were`, and that of `take` is `taken`."),
        ("postponed launch", {"who": "director|producer|project lead", "what": "launch|broadcast|first trial"},
         "The {who} suggested [!postponing=>to postpone] the {what} [until|`Until` marks the end of the delay.] the new software [had been|`Had "
         "been` is a correct past perfect for something finished before a point in the past.] [thoroughly|`Thoroughly` is an adverb describing "
         "`tested`.] [tested|`Tested` is the past participle, which the passive needs.] [by|`By` names the people who do the testing.] the "
         "engineers.",
         "suggested", "`Suggest` is followed by the -ing form, not by `to` and a verb: `postponing`."),
        ("meeting the author", {"who": "students|book club members|trainees", "whom": "author|poet|journalist"},
         "The {who} are looking forward to [!meeting=>meet] the {whom}, [whose|`Whose` shows that the work belongs to the person.] work they "
         "[have been|`Have been` with an -ing form covers a time up to now.] [reading|`Reading` completes the verb after `have been`.] "
         "[for|`For` is used with a length of time.] [several|`Several` goes with the plural noun `months`.] months.",
         "are looking forward to", "In `look forward to`, the word `to` is a preposition, so the -ing form `meeting` follows."),
        ("furniture kit", {"who": "Mei|Tariq|Sofia", "what": "bookcase|tent|garden shed"},
         "{who} managed [!to assemble=>assembling] the {what} [in|`In` with a length of time says how long something took.] an hour, "
         "[although|`Although` introduces a contrast.] the instructions [were|`Were` agrees with the plural noun `instructions`.] [badly|`Badly` "
         "is an adverb describing `written`.] [written|`Written` is the past participle of `write`.].",
         "managed", "`Manage` is followed by `to` and the plain verb: `to assemble`."),
    )),
    Group("tense", "Hard", "Order of events, or a verb form far from the word that decides it", (
        ("late inspectors", {"who": "inspectors|auditors|reporters", "place": "factory|warehouse|mine"},
         "By the time the {who} reached the {place}, the manager [!had already left=>has already left] [for|`Leave for` a place is the correct "
         "combination.] the airport [without|`Without` is followed by the -ing form.] [telling|After `without`, the -ing form is needed.] "
         "[anyone|`Anyone` is right after the negative idea in `without`.] [where|`Where` introduces an indirect question about place.] the "
         "files were.",
         "By the time the {who} reached", "One past event was finished before another past event, `reached`, so the past perfect `had already "
                                          "left` is needed."),
        ("old mill", {"what": "mill|granary|boathouse", "year": "1790|1842|1865", "now": "offices|a museum|a restaurant"},
         "The old {what}, which [!was built=>has been built] in {year}, [has|`Has` agrees with the singular subject, the building.] "
         "[recently|`Recently` goes with the present perfect.] been [converted|`Converted` is the past participle, which the passive needs.] "
         "[into|`Convert into` is the correct combination.] {now} [by|`By` names the people who did the work.] a local firm.",
         "in {year}", "`In {year}` names a finished time, so the simple past `was built` is needed even though the sentence goes on in the "
                      "present perfect."),
        ("early mornings", {"who": "Elena|Kwame|Hiroshi", "job": "pilot|baker|train driver"},
         "[After|`After` introduces the period that explains the result.] ten years [as|`As` means `in the job of`.] a {job}, {who} is used to "
         "[!waking=>wake] early and [rarely|`Rarely` is an adverb of frequency and stands before the verb.] [feels|`Feels` agrees with the "
         "singular subject.] tired [during|`During` is followed by a noun phrase.] long shifts.",
         "is used to", "`Be used to` means `be accustomed to` and is followed by the -ing form: `waking`."),
        ("interpreter's choice", {"who": "interpreter|tour guide|lawyer", "whom": "delegates|visitors|clients"},
         "[Despite|`Despite` is followed by a noun phrase.] the [long|`Long` is an adjective describing `journey`.] journey, the {who} would "
         "rather [!speak=>speaking//to speak] [to|`Speak to` a person is a correct combination.] the {whom} [in person|`In person` is a fixed "
         "phrase.] than write [them|`Them` is the object form.] a letter.",
         "would rather", "`Would rather` is followed by the plain form of the verb, here `speak`, which also matches `write`."),
        ("missing documents", {"what": "documents|coins|paintings", "who": "guards|caretakers|cleaners"},
         "The {what} appear to have been [!stolen=>stole] [during|`During` is followed by a noun phrase.] the night, [although|`Although` "
         "introduces a contrast.] the {who} [insist|`Insist` agrees with a plural subject.] [that|`That` introduces what is claimed.] nobody "
         "[entered|`Entered` takes a direct object, without `into`.] the building.",
         "have been", "After `have been`, the passive needs the past participle, and that of `steal` is `stolen`."),
        ("back in the village", {"who": "Kofi|Annika|Rafael", "place": "a small town|a quiet village|a mountain hut"},
         "Having [!spent=>spend//spending] [many|`Many` goes with the plural noun `years`.] years [abroad|`Abroad` is an adverb and needs no "
         "preposition.], {who} [finds|`Finds` agrees with the singular subject.] [it|`It` prepares for `to adjust`, which comes later.] "
         "difficult [to adjust|`Difficult` is followed by `to` and the plain verb.] to life in {place}.",
         "Having", "`Having` is followed by the past participle to show an earlier action: `having spent`."),
    )),
)

PRONOUNS = (
    Group("pronouns", "Easy", "Pronoun form next to the word that decides it", (
        ("storeroom keys", {"who": "manager|caretaker|librarian", "name": "Ana|Dmitri|Yuki"},
         "The {who} gave {name} and [!me=>I] the keys [to|`The keys to` a room is the correct combination.] the storeroom and [asked|`Asked` "
         "matches the past tense of `gave`.] us [to lock|`Ask someone` is followed by `to` and the plain verb.] [it|`It` refers to the "
         "storeroom.] [at|`At` is used with clock times.] six.",
         "The {who} gave", "The pronoun is an object of `gave`, so the object form `me` is needed, just as it would be without `{name} and`."),
        ("shared office", {"name": "Lena|Joaquin|Farah", "n": "two|three|four"},
         "{name} and [!I=>me] have shared an office [for|`For` is used with a length of time.] {n} years, [but|`But` introduces the contrast.] "
         "we [rarely|`Rarely` is an adverb of frequency and stands before the verb.] [work|`Work` agrees with `we`.] [on|`Work on` a project is "
         "the correct combination.] the same projects.",
         "have shared", "The pronoun is part of the subject of `have shared`, so the subject form `I` is needed."),
        ("helpful nurse", {"who": "nurse|clerk|receptionist", "lang": "three|four|five"},
         "The {who} [!who=>which] answered the phone [was|`Was` agrees with the singular subject.] [extremely|`Extremely` is an adverb "
         "describing `helpful`.] [helpful|`Helpful` is an adjective after `was`.] and [spoke|`Spoke` stays in the past tense like the rest.] "
         "{lang} [languages|The plural is right after `{lang}`.].",
         "The {who}", "A person is referred to with `who`, not `which`."),
        ("early closing", {"what": "museum|swimming pool|library", "thing": "heating|roof|wiring"},
         "The {what} will close [!its=>it's] doors [early|`Early` is an adverb here and never takes -ly.] [on|`On` is used with days of the "
         "week.] Friday [because|`Because` introduces the reason.] the {thing} [needs|`Needs` agrees with the singular noun before it.] "
         "[urgent|`Urgent` is an adjective describing `repairs`.] repairs.",
         "doors", "The possessive is `its`, without an apostrophe; `it's` means `it is`."),
        ("light chairs", {"what": "folding chairs|camp beds|plastic tables", "a": "room|floor"},
         "The new {what} [are|`Are` agrees with the plural subject.] [so|`So` before an adjective goes with the result that follows.] light that "
         "[!they=>it] can be carried [easily|`Easily` is an adverb describing `carried`.] [from|`From` goes with `to`.] one {a} to "
         "[another|`Another` is followed by, or stands for, a singular noun.].",
         "The new {what}", "The pronoun refers to the plural `{what}`, so it is `they`."),
        ("festival costumes", {"who": "children|dancers|actors", "season": "summer|spring|harvest"},
         "The {who} made the costumes [!themselves=>itself] and [wore|`Wore` matches the past tense of `made`.] them "
         "[proudly|`Proudly` is an adverb describing how they wore them.] [at|`At` is the usual preposition with an event.] the {season} "
         "festival, [which|`Which` refers to a thing.] [lasted|`Lasted` is the simple past for a finished event.] two days.",
         "The {who}", "The reflexive form for a plural subject is `themselves`."),
    )),
    Group("pronouns", "Medium", "Pronoun after a preposition, or away from its noun", (
        ("machine manuals", {"what": "machine|sewing machine|microscope", "place": "cabinet|drawer|cupboard"},
         "Each {what} has [!its=>their] own manual, [which|`Which` refers to a thing.] [is|`Is` agrees with the singular noun `manual`.] stored "
         "[in|`In` is the usual preposition here.] the {place} [beside|`Beside` means `next to`.] the door [so that|`So that` introduces a "
         "purpose.] nobody loses it.",
         "Each {what}", "`Each {what}` is singular and names a thing, so the pronoun is `its`."),
        ("two designs", {"what": "design|recipe|route"},
         "Between you and [!me=>I], the first {what} was [considerably|`Considerably` is an adverb strengthening `better`.] [better|`Better` is "
         "the correct comparative of `good`.] than the second, [although|`Although` introduces a contrast.] [few|`Few` goes with the plural noun "
         "`people`.] people [agreed|`Agreed` stays in the past tense like the rest.] with us.",
         "Between you and", "`Between` is a preposition, so the object form `me` follows, also after `you and`."),
        ("prize novel", {"who,what": "author/novel|composer/first opera|director/short film", "place": "library|town hall|college"},
         "The {who} [!whose=>who's] {what} won the prize [last|`Last year` needs no preposition.] year [will speak|`Will speak` fits the future "
         "time given.] [at|`At` is a correct preposition with a place where an event is held.] the {place} [on|`On` is used with days of the "
         "week.] Tuesday [evening|The part of the day follows the name of the day.].",
         "The {who}", "The possessive is `whose`; `who's` means `who is` or `who has`."),
        ("renewal", {"thing,why": "passport/pages are full|parking permit/details are out of date|travel card/journeys are used up"},
         "A {thing} is [usually|`Usually` stands after the verb `is`.] valid [for|`For` is used with a length of time.] ten years, but "
         "[!it=>they] can be renewed [sooner|`Sooner` is the correct comparative of `soon`.] [if|`If` introduces the condition.] [all|`All the` "
         "goes with a plural noun.] the {why}.",
         "A {thing} is", "The pronoun refers to the singular `a {thing}`, so it is `it`."),
        ("busy kitchen", {"who": "chef|event manager|organist", "name": "Diego|Anika|Pavel", "place": "kitchen|hall|building"},
         "The {who} asked {name} and [!her=>she] [to arrive|`Ask someone` is followed by `to` and the plain verb.] [early|`Early` is an adverb "
         "here and never takes -ly.] [because|`Because` introduces the reason.] the {place} [would be|`Would be` is the future seen from a point "
         "in the past.] [unusually|`Unusually` is an adverb describing `busy`.] busy.",
         "The {who} asked", "The pronoun is an object of `asked`, so the object form `her` is needed, just as it would be without `{name} and`."),
        ("single invitation", {"who": "brother|sister|cousin", "what": "ticket|badge|seat number"},
         "The invitation was addressed to my {who} and [!me=>I], [so|`So` introduces the result.] we were [both|`Both` refers to the two "
         "people.] [surprised|`Surprised` describes how people feel; `surprising` would describe the cause.] [when|`When` introduces the time of "
         "the event.] only one {what} [arrived|`Arrived` stays in the past tense like the rest.].",
         "to my {who} and", "The pronoun follows the preposition `to`, so the object form `me` is needed."),
    )),
    Group("pronouns", "Hard", "Pronoun far from its noun, or joining two clauses", (
        ("entrance clock", {"what,part": "clock/hands|fountain/shape|mosaic/brightness",
                            "place": "station entrance|market hall|old bank"},
         "The {what} beside the {place}, [despite|`Despite` is followed by a noun or an -ing form.] [being|After `despite`, the -ing form is "
         "right.] more than a century [old|`Old` completes the measure of age.], still [keeps|`Keeps` agrees with the singular subject.] "
         "[!its=>their] [original|`Original` is an adjective describing the noun after it.] {part}.",
         "The {what}", "The pronoun refers back to the singular `{what}`, so it is `its`."),
        ("happy volunteers", {"act": "volunteer|sing in a choir|walk to work|grow vegetables"},
         "[According to|`According to` is the correct phrase for naming a source.] the survey, [!those=>them] who {act} [regularly|`Regularly` "
         "is an adverb describing the verb.] are [slightly|`Slightly` is an adverb limiting the comparative.] [happier|`Happier` is the correct "
         "comparative of `happy`.] than people who [do not|`Do not` agrees with the plural noun `people`.].",
         "who {act}", "Before a clause with `who`, the word for `the people` is `those`; `them` cannot be the subject of `are`."),
        ("settled dispute", {"what": "dispute over the hedge|argument about parking|question of the shared wall",
                             "who": "landlords|farmers|owners"},
         "The {what}, [which|`Which` refers to a thing.] [had lasted|`Had lasted` is right for something before a point in the past.] for "
         "months, was [finally|`Finally` is an adverb and can stand between the parts of the verb.] settled by the two {who} and [!us=>we] "
         "[without|`Without` is followed by a noun phrase.] [any|`Any` is right after the negative idea in `without`.] help.",
         "by the two {who} and", "The pronoun follows the preposition `by`, so the object form `us` is needed."),
        ("two oak trees", {"what": "stone barns|wooden huts|glass pavilions", "use": "shelter|storage space"},
         "The two {what}, both of [!which=>them] were built [long|`Long before` means `a long time before`.] before the school [opened|`Opened` "
         "is the simple past for a finished event.], [provide|`Provide` agrees with the plural subject.] [useful|`Useful` is an adjective "
         "describing `{use}`.] {use} [during|`During` is followed by a noun phrase.] the winter.",
         "were built", "The words between the commas are a clause that depends on the main one, so they need the joining word `which`; `both of "
                       "them were built` would be a sentence of its own."),
        ("cleaning robot", {"what": "robot|drone|coffee machine", "who": "engineers|technicians"},
         "The {what}, [unlike|`Unlike` is a preposition meaning `different from`.] the earlier models, [can|`Can` is followed by the plain "
         "verb.] test and clean [!itself=>themselves] [without|`Without` is followed by a noun phrase.] [any|`Any` is right after the negative "
         "idea in `without`.] help [from|`Help from` people is the correct combination.] the {who}.",
         "The {what}", "The reflexive pronoun refers to the subject `{what}`, which is singular, not to `models`, so it is `itself`."),
        ("cold lake", {"what": "lake|reservoir|river", "month": "August|midsummer"},
         "The {what}, [!whose=>which its//that its] water [comes|`Comes` agrees with the singular noun `water`.] [from|`Come from` is the "
         "correct combination.] melting snow, [stays|`Stays` agrees with the singular subject.] [cold|`Cold` is an adjective after `stays`, "
         "which works like `is`.] [even|`Even` stands before the words it stresses.] in {month}.",
         "water", "`Whose` joins the clause and shows possession at the same time, and it can refer to things."),
    )),
)

PARALLELISM = (
    Group("parallelism", "Easy", "The odd one out in a short list", (
        ("front desk job", {"calls": "calls|emails|questions", "what": "files|parcels|forms"},
         "The new [job|`Job` can be counted, so it goes with the verb in the singular.] [mainly|`Mainly` is an adverb limiting `involves`.] "
         "involves answering {calls}, [!sorting=>to sort] {what} and greeting visitors [at|`At the desk` is the usual phrase.] the desk "
         "[from|`From` goes with `until`.] nine [until|`Until` marks the end of the period.] noon.",
         "answering", "Items in a list take the same form, so `answering` and `greeting` are matched by `sorting`."),
        ("good guide", {"what": "tour|walk|visit", "a": "patient|friendly"},
         "Our guide was {a}, cheerful and [!knowledgeable=>knew a lot], [so|`So` introduces the result.] the {what} [seemed|`Seemed` "
         "stays in the past tense like the rest.] [much|`Much` can strengthen a comparative.] [shorter|`Shorter` is the correct comparative of "
         "`short`.] than it [really|`Really` is an adverb and can stand before `was`.] was.",
         "{a}, cheerful and", "Items in a list take the same form; the first two are adjectives, so the third is `knowledgeable`."),
        ("free evenings", {"name": "Nadia|Tomasz|Imani", "a": "paint|sew|swim"},
         "In the evenings {name} likes to read, to {a} and [!to cook=>cooking], but [there|`There` introduces the noun that follows.] [is|`Is` "
         "agrees with the noun `time`.] [rarely|`Rarely` stands after the verb `is`.] [enough|`Enough` stands before a noun.] time [for|`Time "
         "for` something is the correct combination.] all three.",
         "to read, to {a} and", "Items in a list take the same form, so `to read` and `to {a}` are matched by `to cook`."),
        ("simple recipe", {"what": "rice|barley|spinach", "n": "ten|twelve|twenty"},
         "The recipe [tells|`Tells` agrees with the singular noun `recipe`.] [you|`Tell` needs the person as its object.] to wash the {what}, "
         "[!boil=>boiling] it [for|`For` is used with a length of time.] {n} minutes and then leave it [in|`In` is the usual preposition here.] "
         "the pan [to cool|`To` with the plain verb shows the purpose.].",
         "to wash", "Items in a list take the same form; after `to`, `wash` and `leave` are matched by `boil`."),
        ("mountain road", {"what": "road|path|track", "a": "narrow|rough"},
         "The {what} was {a}, steep and [!dangerous=>a danger//dangerously], [especially|`Especially` is an adverb picking out one case.] "
         "[in|`In` is used with seasons.] winter, [when|`When` refers to a time.] ice [covered|`Covered` stays in the past tense like the rest.] "
         "[most|`Most of the` is a correct phrase.] of the bends.",
         "{a}, steep and", "Items in a list take the same form; the first two are adjectives, so the third is `dangerous`."),
        ("beach volunteers", {"place": "beach|park|riverbank", "what": "fence|shelter|benches"},
         "The volunteers cleaned the {place}, [!planted=>planting] thirty trees and painted the {what} [in|`In` with a length of time says how "
         "long something took.] [less than|`Less than` is right for an amount of time taken as a whole.] a day, [before|`Before` introduces the "
         "later event.] the rain [began|`Began` is the simple past of `begin`.].",
         "cleaned the {place}", "Items in a list take the same form, so `cleaned` and `painted` are matched by `planted`."),
    )),
    Group("parallelism", "Medium", "Matching forms after both, either and than, or in longer lists", (
        ("evening course", {"what": "practical skills|basic accounting|simple repairs", "who": "people|adults"},
         "The course is [designed|`Designed` is the past participle, which the passive needs.] both to teach {what} and [!to build=>building] "
         "confidence [among|`Among` is used for a group of more than two.] {who} [who|`Who` refers to people.] [have been|`Have been` goes with "
         "a period up to now.] out of work [for|`For` is used with a length of time.] years.",
         "both to teach", "The words after `both` and `and` take the same form, so `to teach` is matched by `to build`."),
        ("ticket booking", {"who": "Visitors|Customers|Fans", "what": "shows|matches|concerts"},
         "{who} can either book tickets online or [!buy=>buying//to buy] them [at|`At the door` is the usual phrase.] the door, "
         "[although|`Although` introduces a contrast.] [popular|`Popular` is an adjective describing `{what}`.] {what} [often|`Often` is an "
         "adverb of frequency and stands before the verb.] [sell|`Sell` agrees with the plural noun `{what}`.] out.",
         "either book", "The words after `either` and `or` take the same form, so `book` is matched by `buy`."),
        ("way to work", {"way": "Cycling|Walking|Rowing", "when": "in spring|on Fridays|before a holiday"},
         "{way} to work is [often|`Often` stands after the verb `is`.] faster than [!driving=>to drive], [especially|`Especially` is an adverb "
         "picking out one case.] {when}, [when|`When` refers to a time.] the main roads [are|`Are` agrees with the plural noun `roads`.] "
         "[unusually|`Unusually` is an adverb describing `crowded`.] crowded.",
         "{way} to work", "The two things compared take the same form, so `{way}` is matched by `driving`."),
        ("respected editor", {"who": "editor|coach|head nurse", "whom": "colleagues|newcomers|trainees"},
         "The {who} is [widely|`Widely` is an adverb describing `respected`.] respected for being fair, for meeting deadlines and [!for "
         "giving=>gives] [clear|`Clear` is an adjective describing `advice`.] advice [to|`Give advice to` a person is the correct combination.] "
         "[younger|`Younger` is the correct comparative of `young`.] {whom}.",
         "for being fair, for meeting deadlines and", "Items in a list take the same form; the first two begin with `for` and an -ing form, so "
                                                      "the third is `for giving`."),
        ("bridge notice", {"what": "bridge|tunnel|coast road", "who": "drivers|cyclists"},
         "The notice explains why the {what} was closed, when it will reopen and [!how {who} can avoid=>{who} avoiding] the area [in the "
         "meantime|`In the meantime` is a fixed phrase.], but [it|`It` refers to the notice.] [is|`Is` agrees with `it`.] [too|`Too` before an "
         "adjective means `more than is good`.] small [to read|`Too` with an adjective is followed by `to` and the plain verb.].",
         "why the {what} was closed", "Items in a list take the same form; the first two are clauses with a question word, so the third is `how "
                                      "{who} can avoid`."),
        ("booking software", {"what": "software|booking system|scanner", "who": "clinics|hotels|libraries"},
         "The new {what} is cheap to install, easy to use and [!simple to update=>updating is simple], [so|`So` introduces the result.] "
         "[most|`Most` stands directly before the noun.] {who} [in|`In` is the usual preposition with `area`.] the area [have|`Have` agrees with "
         "the plural noun `{who}`.] [already|`Already` can stand between the parts of the verb.] adopted it.",
         "cheap to install, easy to use and", "Items in a list take the same form; the first two are an adjective with `to` and a verb, so the "
                                              "third is `simple to update`."),
    )),
    Group("parallelism", "Hard", "Matching parts that stand far apart", (
        ("project aim", {"who,whom": "teachers/students|nurses/patients|librarians/readers"},
         "The aim of the project is not to replace {who} but [!to give=>giving] them [more|`More` is the correct comparative of `much`.] time "
         "[for|`Time for` someone is the correct combination.] the {whom} [who|`Who` refers to people.] [need|`Need` agrees with the plural noun "
         "`{whom}`.] help [most|`Most` is the superlative of `much` and needs no `the` here.].",
         "not to replace", "The words after `not` and `but` take the same form, so `to replace` is matched by `to give`."),
        ("summer fieldwork", {"who": "scientists|students|surveyors", "place": "lakes|caves|valleys", "what": "maps|charts"},
         "The {who} spent the summer collecting samples [from|`From` shows where the samples were taken.] remote {place}, comparing them "
         "[with|`Compare with` is a correct combination.] [older|`Older` is the correct comparative of `old`.] records and [!drawing=>to draw] "
         "{what} of the [affected|`Affected` is a participle used as an adjective.] areas.",
         "collecting", "Items in a list take the same form, so `collecting` and `comparing` are matched by `drawing`."),
        ("safety inspection", {"what": "wiring was old|roof was leaking|staircase was unsafe"},
         "The inspector found that the {what}, that the exits [were|`Were` agrees with the plural noun `exits`.] [poorly|`Poorly` is an adverb "
         "describing `marked`.] [marked|`Marked` is the past participle, which the passive needs.] and [!that the alarms had=>the alarms having] "
         "[never|`Never` can stand between the parts of the verb.] [been tested|`Been tested` completes the passive perfect.].",
         "found that the {what}, that", "The three findings take the same form; the first two are clauses with `that`, so the third is `that the "
                                        "alarms had`."),
        ("charity income", {"what": "charity|small museum|community garden", "n": "forty|sixty"},
         "The {what} relies on donations [from|`Donations from` people is the correct combination.] local shops, on grants from "
         "[several|`Several` goes with the plural noun `trusts`.] trusts and [!on=>by] the [unpaid|`Unpaid` is a participle used as an "
         "adjective.] work [of|`The work of` people is the correct combination.] its {n} helpers.",
         "relies on donations", "All three sources depend on `relies` and take the same preposition, so the third begins with `on` too."),
        ("learning to sail", {"what,where": "sail/at sea|climb/in the mountains|ski/on steep slopes"},
         "Learning to {what} [safely|`Safely` is an adverb describing the verb.] [requires|`Requires` agrees with the subject `learning`, which "
         "is singular.] not only patience but also [!courage=>to be brave], [because|`Because` introduces the reason.] conditions [can "
         "change|`Can` is followed by the plain form `change`.] [without|`Without warning` is a fixed phrase.] warning {where}.",
         "not only patience", "The words after `not only` and `but also` take the same form; `patience` is a noun, so the noun `courage` matches "
                              "it."),
        ("small leaks", {"what": "leak|crack|fault", "who": "tenants|owners|managers"},
         "To ignore a small {what} is [!to invite=>inviting] a [much|`Much` can strengthen a comparative.] [larger|`Larger` is the correct "
         "comparative of `large`.] problem, [as|`As` here introduces a clause that comments on the sentence.] the {who} of the building "
         "[have|`Have` agrees with the plural noun `{who}`.] [recently|`Recently` goes with the present perfect.] discovered.",
         "To ignore", "The two sides of `is` take the same form, so `to ignore` is matched by `to invite`."),
    )),
)

COMPARISONS = (
    Group("comparisons", "Easy", "Forms of the comparative and superlative", (
        ("office printer", {"what": "printer|scanner|kettle"},
         "[Although|`Although` introduces a contrast.] it [cost|`Cost` is also the past form of the verb.] [less|`Less` is right for an amount "
         "of money.], the new {what} is [!faster=>more faster] than the old one, and it [rarely|`Rarely` is an adverb of frequency "
         "and stands before the verb.] [breaks|`Breaks` agrees with `it`.] down.",
         "than the old one", "`Fast` is a short adjective, so its comparative is `faster`, without `more`."),
        ("old town towers", {"what": "towers|chimneys|statues", "n": "seven|nine|twelve"},
         "[According to|`According to` is the correct phrase for naming a source.] our guide, this is the [!tallest=>taller//most tallest] of "
         "the {n} {what} [in|`In` is the usual preposition with a town.] the old town, [and|`And` joins two facts that agree.] it can [be|`Can` "
         "is followed by the plain form `be`.] seen [from|`From` shows the place of the viewer.] every nearby village.",
         "of the {n} {what}", "One out of more than two is picked out with the superlative, `tallest`."),
        ("short meeting", {"what": "meeting|rehearsal|lesson", "who": "everyone|everybody"},
         "Today's {what} was [not|`Not` makes the comparison negative.] as long [!as=>than] yesterday's, [so|`So` introduces the result.] {who} "
         "[was|`Was` agrees with the singular `{who}`.] [able|`Able` is an adjective followed by `to` and a verb.] [to leave|`Able` is followed "
         "by `to` and the plain verb.] early.",
         "as long", "A comparison that begins with `as` continues with `as`: `as long as`."),
        ("clear maps", {"what": "map|guidebook|diagram", "who": "beginners|visitors"},
         "[For|`For` shows who the opinion concerns.] {who}, the second {what} is [!better=>more better] than the first "
         "[because|`Because` introduces the reason.] it [shows|`Shows` agrees with `it`.] every footpath [clearly|`Clearly` is an adverb "
         "describing how it shows them.] [and|`And` joins two verbs with the same subject.] uses larger print.",
         "than the first", "The comparative of `good` is `better`, and it is never used with `more`."),
        ("summit routes", {"what": "summit|waterfall|lighthouse", "side": "northern|eastern|western"},
         "Of all the routes to the {what}, the {side} one is the [!steepest=>steeper//most steepest], [although|`Although` introduces a "
         "contrast.] it [is|`Is` agrees with `it`.] [also|`Also` stands after the verb `is`.] the [shortest|`Shortest` is the superlative, right "
         "for one out of many.] and [easily|`Easily the` means `clearly the` before a superlative.] the prettiest.",
         "Of all the routes", "`Of all` picks one out of many, so the superlative `steepest` is needed."),
        ("coloured boxes", {"a,b": "red/blue|wooden/plastic|large/small"},
         "The {a} boxes [in|`In` is the usual preposition here.] the corner are [!heavier=>more heavier] than the {b} ones, [so|`So` "
         "introduces the result.] [please|`Please` can stand before an instruction.] [lift|`Lift` is the plain form, right for an instruction.] "
         "them [carefully|`Carefully` is an adverb describing `lift`.].",
         "than the {b} ones", "`Than` needs a comparative before it, and that of `heavy` is `heavier`, without `more`."),
    )),
    Group("comparisons", "Medium", "Comparisons in pairs of words, or with a pronoun", (
        ("northern summers", {"what": "summers|winters|harvests", "a,b": "drier/rain falls|sunnier/rain falls|calmer/storms arrive"},
         "The {what} [here|`Here` is an adverb of place.] are [much|`Much` can strengthen a comparative.] {a} than [!those=>that] [in|`In` is "
         "used with a region such as `the north`.] the north, [where|`Where` refers to a place.] {b} [almost|`Almost` stands before the word it "
         "limits.] [daily|`Daily` is also an adverb.].",
         "The {what}", "The pronoun stands for the plural `{what}`, so it is `those`."),
        ("this year's harvest", {"what": "harvest|apple crop|catch", "why": "drought|frost|bad weather"},
         "The {what} this year was [almost|`Almost` stands before the word it limits.] twice as large [!as=>than] last year's, [which|`Which` "
         "refers to a thing.] [had been|`Had been` is right for something before a point in the past.] [badly|`Badly` is an adverb describing "
         "`affected`.] affected [by|`By` names the cause in the passive.] {why}.",
         "twice as large", "A comparison that begins with `as` continues with `as`: `twice as large as`."),
        ("stored samples", {"what": "samples|seeds|negatives", "how": "carefully|securely"},
         "The more {how} the {what} are [packed|`Packed` is the past participle, which the passive needs.], the [!longer=>longest] they [can "
         "be|`Can` is followed by the plain form `be`.] [kept|`Kept` is the past participle, which the passive needs.] [without|`Without` is "
         "followed by the -ing form.] [losing|After `without`, the -ing form is needed, and `lose` has one `o`.] quality.",
         "The more {how}", "In the pattern `the more ..., the ...`, both parts take a comparative, so the second is `longer`."),
        ("hard worker", {"who": "apprentice|student|violinist", "name": "Yusuf|Greta|Lucia"},
         "No other {who} [in|`In a group` is the usual phrase.] the group works as hard [!as=>than//like] {name}, [who|`Who` refers to a "
         "person.] [often|`Often` is an adverb of frequency and stands before the verb.] [stays|`Stays` agrees with the singular subject.] "
         "[late|`Late` is an adverb here; `lately` means `recently`.] to finish a difficult task.",
         "works as hard", "A comparison that begins with `as` continues with `as`: `as hard as`."),
        ("quiet hotel", {"what": "hotel|campsite|guest house"},
         "The {what} is [no|`No` can stand before a comparative and means `not at all`.] more expensive [!than=>as//then] the one we "
         "[used|`Used` is the simple past, which fits `last year`.] last year, and its rooms [are|`Are` agrees with the plural noun `rooms`.] "
         "[far|`Far` can strengthen a comparative.] [quieter|`Quieter` is a correct comparative of `quiet`.].",
         "more expensive", "A comparative such as `more expensive` is followed by `than`."),
        ("patients seen", {"what": "clinic|hospital|eye hospital", "n": "month|whole month"},
         "The new {what} [treats|`Treats` agrees with the singular subject.] [!as many=>as much] patients [in|`In` with a length of "
         "time says how long something takes.] a week as the old one [did|`Did` stands for `treated`, so nothing is missing.] [in|`In` with a "
         "length of time says how long something took.] a {n}, [so|`So` introduces the result.] waiting times have fallen.",
         "patients", "Patients can be counted, so the comparison is made with `as many`."),
    )),
    Group("comparisons", "Hard", "Comparing like with like", (
        ("small firms' salaries", {"what": "salaries|holidays|pensions", "a": "better|more generous"},
         "The {what} [offered|`Offered` is a past participle meaning `that are offered`.] [by|`By` names the giver.] the [smaller|`Smaller` is a "
         "correct comparative, setting these firms against the others.] firms are [often|`Often` stands after the verb `are`.] {a} than [!those "
         "of their larger rivals=>their larger rivals], [although|`Although` introduces a contrast.] [few|`Few` goes with the plural noun "
         "`applicants`.] applicants know this.",
         "The {what}", "The {what} of one group must be compared with the {what} of the other, not with the rivals themselves, so `those of` is "
                       "needed."),
        ("town population", {"a": "Harrowdale|Eastmere|Port Selby", "n": "three|four"},
         "The population of {a} is [now|`Now` fits the present tense.] [nearly|`Nearly` stands before the word it limits.] twice [!that=>those] "
         "of the {n} [nearby|`Nearby` is an adjective here and can stand before the noun.] villages [combined|`Combined` means `taken "
         "together`.], [which|`Which` refers to things.] have [hardly|`Hardly` means `almost not` and fits between the parts of the verb.] "
         "grown.",
         "The population", "The pronoun stands for the singular `population`, not for `villages`, so it is `that`."),
        ("camera battery", {"what,part": "camera/battery|phone/screen|vacuum cleaner/filter"},
         "Unlike the {part} in the old {what}, [!the {part} in the new one=>the new {what}] [can be|`Can` is followed by the plain form `be`.] "
         "replaced [in|`In` with a length of time says how long something takes.] [less than|`Less than` is right for an amount of time.] a "
         "minute, [even|`Even` stands before the words it stresses.] [by|`By` names the person who does the action in the passive.] a beginner.",
         "Unlike the {part} in the old {what}", "`Unlike` must compare like with like: a {part} with a {part}, not a {part} with a whole {what}."),
        ("fastest ferry", {"name": "Kestrel|Northern Star|Marigold", "month": "May|October"},
         "The {name}, [which|`Which` refers to a thing.] [joined|`Joined` takes a direct object, without `to`.] the company's fleet in {month}, "
         "is faster than [!any other=>any] ferry in that fleet and [uses|`Uses` agrees with the singular subject.] [far|`Far` can strengthen a "
         "comparative.] [less|`Less` is used with things that cannot be counted, such as fuel.] fuel.",
         "in that fleet", "The ferry is itself part of the fleet and cannot be faster than itself, so it is compared with `any other` ferry."),
        ("second edition", {"what": "edition|version", "extra": "maps|tables|drawings"},
         "The second {what} of the manual is as [!clear as=>clear], [if|`If not` here means `perhaps even`.] not clearer than, the first, and it "
         "[contains|`Contains` agrees with `it`.] [several|`Several` goes with a plural noun.] [useful|`Useful` is an adjective describing "
         "`{extra}`.] {extra} [as well|`As well` means `also` and stands at the end.].",
         "clearer than", "Two comparisons are joined here and each must be complete: `as clear as` and `clearer than`."),
        ("museum entry fee", {"what": "museum|castle|zoo", "x": "gallery|palace|aquarium"},
         "[This|`This` goes with the singular noun `year`.] year the entry fee at the {what} is [only|`Only` stands before the words it limits.] "
         "slightly higher than [!that at the {x}=>the {x}], [but|`But` introduces the contrast.] it [includes|`Includes` agrees with `it`.] a "
         "[guided|`Guided` is a participle used as an adjective.] tour.",
         "the entry fee at the {what}", "A fee must be compared with another fee, not with a place, so `that at` is needed."),
    )),
)

GROUPS = (*AGREEMENT, *TENSE, *PRONOUNS, *PARALLELISM, *COMPARISONS)
