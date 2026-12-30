"""More sentences for sentence correction: idiom, word choice, adjectives and adverbs, sentence structure, concision, conditionals.

The frames are written as in _grammar_options.py. In the concision frames a wrong version says the same thing twice or breaks a
rule of grammar; none is only a little longer than it need be.
"""
from __future__ import annotations

from ._grammar import Group

IDIOM = (
    Group("idiom", "Easy", "Everyday words and what follows them", (
        ("puzzle solvers", {"who": "sisters|brothers|friends", "what": "puzzles|riddles|crosswords"},
         "The two {who} are very ___.",
         "good [at solving=>in solving|`Good` in the sense of `skilled` is followed by `at`.//on solving|`Good` in the sense of `skilled` is "
         "followed by `at`.//to solve|`Good` in the sense of `skilled` is followed by `at` and the -ing form.//with solving|`Good` in the sense of "
         "`skilled` is followed by `at`.] {what}",
         "`Good` in the sense of `skilled` is followed by `at` and the -ing form."),
        ("seeing you again", {"when": "in the spring|next month|at the wedding"},
         "We are looking ___ {when}.",
         "forward [to seeing=>to see|In `look forward to`, the word `to` is a preposition, so the -ing form follows.//for seeing|The fixed phrase "
         "is `look forward to`.//at seeing|The fixed phrase is `look forward to`.//seeing|The fixed phrase is `look forward to`, and here the `to` "
         "is missing.] you",
         "In `look forward to`, the word `to` is a preposition, so the -ing form follows."),
        ("fog on the line", {"what": "train|ferry|flight", "why": "fog|snow|storm"},
         "The {what} was two hours late ___ on board.",
         "[because of=>because|`Because` is followed by a clause with a verb; before a noun, `because of` is used.//due of|`Due` is followed by "
         "`to`, not by `of`.] the {why} and the [number=>amount|Passengers can be counted, so `number` is needed.] of passengers",
         "Before a noun, `because of` is used, and things or people that can be counted take `number`."),
        ("earlier flight", {"name": "Marta|Samir|Yuki", "what": "flight|train|boat"},
         "{name} decided ___ noon.",
         "[to take=>taking|`Decide` is followed by `to` and the plain verb.//for taking|`Decide` is followed by `to` and the plain verb.] the "
         "{what} that [leaves=>leave|`That` stands for the singular `{what}`.] [at=>on|`At` is used with a time of day; `on` goes with days.]",
         "`Decide` is followed by `to` and the plain verb."),
        ("training staff", {"who": "manager|head nurse|chief engineer", "whom": "staff|volunteers|assistants"},
         "The {who} is responsible ___.",
         "[for training=>of training|`Responsible` for a task is followed by `for` and the -ing form.//to train|`Responsible` for a task is "
         "followed by `for` and the -ing form.//to training|`Responsible` for a task is followed by `for` and the -ing form.//in "
         "training|`Responsible` for a task is followed by `for` and the -ing form.] new {whom}",
         "`Responsible` for a task is followed by `for` and the -ing form."),
    )),
    Group("idiom", "Medium", "Verbs with a fixed preposition, with a second mistake to avoid", (
        ("missing bag", {"who": "guard|shopkeeper|cleaner", "what": "bag|bicycle|suitcase"},
         "The {who} accused a customer ___.",
         "[of taking=>for taking|`Accuse` someone is followed by `of`.//with taking|`Accuse` is followed by `of`; it is `charge` that takes "
         "`with`.//to have taken|`Accuse` someone is followed by `of` and the -ing form.] a {what} that [belonged=>was belonged|`Belong` has no "
         "object, so it cannot be passive.] to [me=>I|After the preposition `to`, the object form `me` is needed.]",
         "`Accuse` someone is followed by `of` and the -ing form."),
        ("heavy traffic", {"why": "heavy traffic|broken bridge|snow", "where": "station|stadium|airport"},
         "The {why} ___ yesterday.",
         "[prevented=>has prevented|`Yesterday` is a finished time, so the simple past is needed.] us [from reaching=>to reach|`Prevent` someone "
         "is followed by `from` and the -ing form.//of reaching|`Prevent` someone is followed by `from` and the -ing form.//for reaching|`Prevent` "
         "someone is followed by `from` and the -ing form.] the {where}",
         "`Prevent` someone is followed by `from` and the -ing form."),
        ("climbers at the top", {"who": "climbers|sisters|cyclists", "what": "top|pass|hut"},
         "___ the {what} before dark.",
         "[Despite=>Despite of|`Despite` is never followed by `of`; that belongs to `in spite of`.//In spite|The full phrase is `in spite of`.] "
         "the wind, the {who} succeeded [in reaching=>to reach|`Succeed` is followed by `in` and the -ing form.//with reaching|`Succeed` is "
         "followed by `in` and the -ing form.]",
         "`Despite` takes a noun directly, and `succeed` is followed by `in` and the -ing form."),
        ("cost of a trip", {"what": "trip|holiday|course", "it": "take part|sign up"},
         "The cost of the {what} ___.",
         "[depends=>depend|The subject is the singular `cost`.] [on=>of|`Depend` is followed by `on`.//from|`Depend` is followed by `on`.] how "
         "[many=>much|People can be counted, so `many` is needed.] people {it}",
         "`Depend` is followed by `on`, and people can be counted, so `how many` is needed."),
        ("work of art", {"what": "bridge|garden|tower"},
         "The old {what} ___ in the country.",
         "is regarded [as=>to be|`Regard` something is followed by `as`.//like|`Regard` something is followed by `as`.] one of the "
         "[finest=>most finest|`Finest` is already the superlative, so `most` must not be added.] [{what}s=>{what}|After `one of the`, the noun is plural.]",
         "`Regard` is followed by `as`, and `one of the` by a superlative and a plural noun."),
    )),
    Group("idiom", "Hard", "Fixed prepositions together with tense, agreement or word choice", (
        ("survey results", {"what": "survey|inspection|test", "who": "managers|builders|teachers"},
         "The results of the {what}, which were published in May, ___ told us a month earlier.",
         "[are=>is|The subject is the plural `results`, not `{what}` or `May`.] not consistent [with=>to|`Consistent` is followed by `with`.] what "
         "the {who} [had=>have|`A month earlier` looks back from a past event, so the past perfect is needed.]",
         "The subject is `results`, `consistent` is followed by `with`, and the telling came before the publishing."),
        ("advice for patients", {"what": "tablets|drops|capsules"},
         "Every patient who ___ should always ask a doctor before using these {what}, even if an earlier box caused no trouble.",
         "[is=>are|`Who` stands for the singular `every patient`.] allergic [to=>of|`Allergic` is followed by `to`.//for|`Allergic` is followed by "
         "`to`.] nuts or [especially=>especial|The word describes `sensitive`, so the adverb is needed.] sensitive [to=>for|`Sensitive` is "
         "followed by `to`.] milk",
         "Both `allergic` and `sensitive` are followed by `to`, and `every patient` is singular."),
        ("quick recovery", {"who": "doctor|coach|vet", "whose": "patient's|runner's|horse's"},
         "In a short note, the {who} ___, not to the new medicine that had been started the day before.",
         "[attributed=>contributed|`Contribute to` means `help to cause`; `attribute` is the verb for naming a cause.] the {whose} quick recovery "
         "[to=>on|`Attribute` a result is followed by `to` its cause.//with|`Attribute` a result is followed by `to` its cause.] plenty of rest "
         "and [less=>fewer|Work is an amount here, so `less` is needed.] work",
         "A result is `attributed to` its cause, and work is an amount, which takes `less`."),
        ("building repairs", {"what": "museum|library|school", "part": "roof|floor|staircase"},
         "Although it was restored only ten years ago, the {what} ___ before the winter.",
         "is already in need [of=>for|The fixed phrase is `in need of`.//to|The fixed phrase is `in need of`.] a new {part}, [which=>what|`What` "
         "cannot refer back to a noun such as `{part}`.] [has=>have|`Which` stands for the singular `{part}`.] to be installed",
         "The fixed phrase is `in need of`, and `which` refers back to the noun."),
        ("closing without asking", {"who": "residents|players|assistants", "what": "garden|clubhouse|workshop"},
         "Several of the {who} ___ without asking them first, and two of them wrote to the director to complain.",
         "strongly [objected to=>objected against|`Object` is followed by `to`.//objected|`Object` needs `to` before the thing that is opposed.] "
         "the decision [to close=>of closing|`Decision` is followed by `to` and the plain verb.//for closing|`Decision` is followed by `to` and "
         "the plain verb.] the old {what}",
         "`Object` is followed by `to` and a noun, and `decision` by `to` and the plain verb."),
    )),
)

WORDS = (
    Group("words", "Easy", "Common pairs of words that are often confused", (
        ("no effect", {"what": "medicine|cream|treatment", "who": "patient|horse|child"},
         "The {what} had ___.",
         "no [effect=>affect|`Affect` is a verb; the noun is `effect`.] [on=>to|`Effect` is followed by `on`.//for|`Effect` is followed by `on`.] "
         "the {who}",
         "The noun is `effect`, and it is followed by `on`."),
        ("umbrella until Friday", {"what": "umbrella|dictionary|camera", "when": "Friday|tomorrow|the weekend"},
         "Could you ___ {when}?",
         "[lend me=>borrow me|To `borrow` is to take; the person who gives `lends`.//borrow to me|To `borrow` is to take; the person who gives "
         "`lends`.] your {what} [until=>by|`By` names the latest time for one action; `until` is for something that goes on.]",
         "The person who gives something for a time `lends` it."),
        ("heavy box", {"what": "box|bucket|bench"},
         "The {what} is ___.",
         "[too=>to|`To` cannot stand before an adjective; `too` means `more than is possible or wanted`.//so|`So` needs `that` and a clause after "
         "it; `too` goes with `to` and a verb.] heavy for one person [to lift=>for lifting|After `too heavy`, purpose is shown by `to` and the "
         "plain verb.//lifting|After `too heavy`, purpose is shown by `to` and the plain verb.]",
         "The pattern is `too heavy to lift`."),
        ("waiting for a reply", {"what,it": "school/invitation|bakery/order|museum/offer"},
         "We do not know ___.",
         "[whether=>weather|`Weather` means rain, wind and sunshine; the word for a choice is `whether`.] the {what} will [accept=>except|`Except` "
         "means `leaving out`; the verb for `take` is `accept`.] [our=>are|`Are` is a verb; the possessive is `our`.] {it}",
         "`Whether` introduces a choice, and `accept` means `say yes to`."),
        ("muddy boots", {"who": "gardeners|children|hikers"},
         "The {who} ___ outside the door.",
         "left [their=>there|`There` refers to a place; the possessive is `their`.//they're|`They're` means `they are`; the possessive is "
         "`their`.] muddy boots [lying=>laying|lie]",
         "The possessive is `their`, and the verb for resting somewhere is `lie`."),
    )),
    Group("words", "Medium", "Similar words in a longer phrase, with a second mistake to avoid", (
        ("higher prices", {"who": "company|bakery|cinema"},
         "The {who} ___ a small amount.",
         "has decided to [raise=>rise|`Rise` has no object; to make something higher is to `raise` it.] [its=>it's|its] prices [by=>with|The size "
         "of a change is given with `by`.]",
         "To make something higher is to `raise` it, and the possessive of `it` is `its`."),
        ("easy advice", {"who": "pharmacist's|trainer's|lawyer's"},
         "The {who} ___.",
         "[advice=>advise|`Advise` is the verb; the noun is `advice`.//advices|`Advice` cannot be counted, so it has no plural.] "
         "[was=>were|`Advice` is singular, so the verb is `was`.] [clear=>clearly|After `was`, an adjective describes the subject.] and easy to "
         "follow",
         "The noun is `advice`, which cannot be counted and takes a singular verb."),
        ("lost property", {"what": "ticket|key|badge", "who": "guard|caretaker|receptionist"},
         "If you ___, please tell the {who} at once.",
         "[lose=>loose|`Loose` is an adjective meaning `not tight`; the verb is `lose`.] your {what} or [leave=>leaving|`Or` joins two verbs of "
         "the same form.] it [lying=>laying|lie] somewhere",
         "The verb is `lose`, and the verb for resting somewhere is `lie`."),
        ("main product", {"what": "factory|region|island", "is": "steel|tea|paper"},
         "The {what}'s ___ {is}.",
         "[principal=>principle|A `principle` is a rule; the word for `main` is `principal`.] product [for=>since|`Since` goes with a starting "
         "point; a length of time takes `for`.] many years [has been=>have been|The subject is the singular `product`, not `years`.//is|perfect]",
         "The word for `main` is `principal`, and the singular `product` takes `has been`."),
        ("on the sofa", {"who": "cat|baby|patient", "where": "on the sofa|by the window|in the shade"},
         "The {who} ___ since noon.",
         "[has been=>is|perfect] [lying=>laying|lie] {where} [quite=>quiet|`Quiet` means `silent`; the word for `rather` is `quite`.] happily",
         "The verb for resting somewhere is `lie`, and `since noon` calls for the present perfect."),
    )),
    Group("words", "Hard", "Words of similar form in long sentences, together with a rule of grammar", (
        ("two prices", {"what": "jars|notebooks|lamps", "a,b": "five/nine|six/ten"},
         "The two {what} that we ordered, a small one and a large one, ___ we had expected to pay.",
         "cost {a} and {b} dollars [respectively=>respectfully|`Respectfully` means `with respect`; `respectively` means `in the same order`.], "
         "which was [considerably=>considerable|The word describes `less`, so the adverb is needed.//considerately|`Considerately` means `kindly`; "
         "`considerably` means `a good deal`.] less [than=>then|than]",
         "`Respectively` means `in the same order`, and the adverb `considerably` strengthens `less`."),
        ("stage lighting", {"what": "lighting|music|scenery"},
         "The critics wrote that the new {what} ___, although everyone agreed that it had been very expensive.",
         "neither [complemented=>complimented|To `compliment` is to praise; to go well with something is to `complement` it.] the dance "
         "[nor=>or|`Neither` is paired with `nor`.] [affected=>effected|affect] [its=>it's|its] success",
         "To go well with something is to `complement` it, and to have an influence on something is to `affect` it."),
        ("believable story", {"who": "judge|teacher|editor", "what": "account|explanation|story"},
         "The {who} said that the {what} ___ that nobody else in the room had noticed.",
         "was [credible=>credulous|`Credulous` describes a person who believes too easily; a story is `credible`.] on the whole but "
         "[contained=>containing|`But` joins two verbs, and the second must be finite like `was`.] [several=>much|Contradictions can be counted, "
         "so `much` does not fit.] contradictions",
         "A story that can be believed is `credible`, and `was` is matched by another finite verb, `contained`."),
        ("smoke alarm", {"where": "kitchen|laundry|bathroom"},
         "The old smoke alarm in the {where} was ___ almost every day, and last month we replaced it.",
         "so [sensitive=>sensible|`Sensible` means `reasonable`; something that reacts to very little is `sensitive`.] [to=>for|`Sensitive` is "
         "followed by `to`.] steam [that=>as|The pattern is `so ... that`.] it went off",
         "Something that reacts to very little is `sensitive to` it, and the pattern is `so ... that`."),
        ("path after the storm", {"who": "guide|ranger|farmer", "what": "path|bridge|lower trail"},
         "Before the walk began, the {who} ___ by the storm two nights earlier.",
         "[assured=>ensured|To `ensure` is to make certain; to tell someone firmly is to `assure` them.//insured|To `insure` is to protect against "
         "loss; to tell someone firmly is to `assure` them.] everyone that the {what} [had=>has|`Two nights earlier` looks back from a past event, "
         "so the past perfect is needed.] not been [affected=>effected|affect]",
         "To tell someone firmly is to `assure` them, and to have an influence on something is to `affect` it."),
    )),
)

ADVERBS = (
    Group("adverbs", "Easy", "Adjective after `be` and similar verbs, adverb after others", (
        ("children at play", {"who": "children|puppies|cousins", "where": "in the garden|on the beach"},
         "The {who} were ___.",
         "playing [happily=>happy|adverb] and [unusually=>unusual|The word describes the adverb `quietly`, so an adverb is needed.] "
         "[quietly=>quiet|adverb] {where}",
         "`Happily` and `quietly` tell how they were playing, so adverbs are needed."),
        ("salty soup", {"what": "soup|sauce|cheese"},
         "The {what} tastes ___.",
         "[strange=>strangely|After `taste`, an adjective describes the subject.] and [much too=>too much|Before an adjective, the order is `much "
         "too`.//much to|`To` cannot stand before an adjective; `too` means `more than is wanted`.] salty",
         "After `taste`, adjectives describe the subject."),
        ("careful driver", {"name": "Ravi|Ingrid|Chinwe"},
         "{name} is a ___.",
         "[really=>real|The word describes `careful`, so the adverb `really` is needed.] careful driver who always [brakes=>brake|`Who` stands for "
         "the singular `driver`.] [gently=>gentle|adverb]",
         "Adverbs describe the adjective `careful` and the verb `brakes`, and `who` is singular here."),
        ("easy exam", {"who": "students|players|beginners", "what": "exam|puzzle|course"},
         "The {who} finished the {what} ___.",
         "[easily=>easy|adverb] and [surprisingly=>surprising|The word describes the adverb `quickly`, so an adverb is needed.] "
         "[quickly=>quick|adverb]",
         "`Easily` and `quickly` tell how they finished, so adverbs are needed."),
        ("last night's concert", {"who": "singer|pianist|dancer|violinist"},
         "Last night the {who} performed ___ for ten minutes.",
         "[so well=>so good|`Good` is an adjective; how someone performs is described with `well`.//too well|`Too` cannot be followed by `that`; "
         "the pattern is `so ... that`.] that we [clapped=>clap|`Last night` calls for the past tense.]",
         "How someone performs is described with the adverb `well`, and `so` stands before it."),
    )),
    Group("adverbs", "Medium", "Adjective and adverb side by side", (
        ("voice on the phone", {"who": "manager|caller|receptionist"},
         "The {who} ___ on the phone.",
         "sounded [calm=>calmly|After `sound`, an adjective describes the subject.] but spoke [unusually=>unusual|The word describes the adverb "
         "`quickly`, so an adverb is needed.] [quickly=>quick|adverb]",
         "After `sound` an adjective describes the subject, but `spoke` is described by an adverb."),
        ("museum visit", {"who": "visitors|students|tourists", "what": "museum|cave|castle"},
         "The {who} found the {what} ___.",
         "[surprisingly=>surprising|The word describes `interesting`, so the adverb is needed.] [interesting=>interested|`Interested` describes a "
         "person's feeling; the {what} is `interesting`.] but very [badly=>bad|The word describes `lit`, so the adverb is needed.] lit",
         "Adverbs describe `interesting` and `lit`, and the thing that causes interest is `interesting`."),
        ("training for a race", {"who": "runners|swimmers|rowers", "when": "May|the autumn|last year"},
         "The {who} ___ {when}.",
         "have been training [regularly=>regular|adverb] and [intensively=>intensive|adverb] [since=>for|`For` goes with a length of time; a "
         "starting point takes `since`.]",
         "Adverbs describe the training, and `since` goes with a starting point."),
        ("sleeping baby", {"who": "baby|patient|dog"},
         "The {who} ___.",
         "looks [peaceful=>peacefully|After `look`, an adjective describes the subject.] and is breathing [gently=>gentle|adverb] and "
         "[regularly=>regular|adverb]",
         "After `look` an adjective describes the subject, but `is breathing` is described by adverbs."),
        ("decorated hall", {"what": "hall|boat|room"},
         "The {what} ___.",
         "was [beautifully=>beautiful|The word describes `decorated`, so the adverb is needed.] decorated but felt [strangely=>strange|The word "
         "describes `cold`, so the adverb is needed.] [cold=>coldly|After `feel`, an adjective describes the subject.]",
         "An adverb describes `decorated`, but after `feel` an adjective describes the subject."),
    )),
    Group("adverbs", "Hard", "Several describing words in one long sentence, each with a different job", (
        ("old cloth", {"what": "cloth|leather|blanket"},
         "Although the {what} looks ___ than anything that is sold in the shops today.",
         "[rough=>roughly|After `look`, an adjective describes the subject.] and smells [strange=>strangely|After `smell`, an adjective describes "
         "the subject.], it is far more [carefully=>careful|The word describes `made`, so the adverb is needed.] made",
         "After `look` and `smell` adjectives describe the subject, but an adverb describes `made`."),
        ("useful description", {"what": "manual|leaflet|article", "it": "problem|route|machine"},
         "The {what} that we were given ___, so even beginners can follow it without any help.",
         "explains the {it} [clearly=>clear|adverb] and is [logically=>logical|The word describes `arranged`, so the adverb is needed.] arranged "
         "and [attractively=>attractive|The word describes `illustrated`, so the adverb is needed.] illustrated",
         "All three words describe verb forms, `explains`, `arranged` and `illustrated`, so adverbs are needed."),
        ("open door", {"what": "door|gate|window"},
         "When we came back from the beach, we noticed that the {what} ___ in the wind.",
         "was [slightly=>slight|The word describes `open`, so the adverb is needed.] open and that the curtains [were=>was|The subject is the "
         "plural `curtains`.] moving [gently=>gentle|adverb]",
         "Adverbs describe `open` and `were moving`, and the plural `curtains` takes `were`."),
        ("two plans", {"what": "plans|maps|diagrams"},
         "Of the two {what} that the builder showed us, the second ___, though neither was perfect.",
         "was [more clearly=>more clear|The word describes `drawn`, so the adverb is needed.] drawn and [considerably=>considerable|The word "
         "describes `easier`, so the adverb is needed.] [easier=>more easier|double] to read than the first",
         "Adverbs describe `drawn` and `easier`, and `easier` is already a comparative."),
        ("new rules", {"what": "rules|timetables|machines", "n": "month|week"},
         "The new {what} have been in use for only a {n}, but ___.",
         "they are already working [well=>good|How something works is described with the adverb `well`.] and have proved "
         "[surprisingly=>surprising|The word describes `popular`, so the adverb is needed.] [popular=>popularly|After `prove`, an adjective "
         "describes the subject.] with the staff",
         "`Well` describes the verb `are working`, while the adjective `popular` follows `have proved`."),
    )),
)

STRUCTURE = (
    Group("structure", "Easy", "Joining two short clauses", (
        ("turning back", {"a": "dark|cold|late", "who": "we|the others|the two hikers"},
         "It was getting {a}, ___ back.",
         "[so=>therefore|`Therefore` cannot join two sentences after a comma.//because of this|Two complete sentences cannot be joined by a comma "
         "alone.] {who} [turned=>turning|The clause needs a finite verb.]",
         "`So` joins the two clauses, and each of them has a finite verb."),
        ("rainy picnic", {"what": "picnic|parade|boat race"},
         "___ all day, the {what} went ahead.",
         "[Although=>Despite|`Despite` is followed by a noun, not by a clause.//However|`However` cannot join a clause to the rest of the "
         "sentence.] it [rained=>rains|`Went ahead` shows that the past tense is needed.]",
         "`Although` joins a clause of contrast to the main clause."),
        ("map shop", {"what": "maps|kites|clocks", "when": "month|year"},
         "The shop ___ last {when}.",
         "[that sold=>sold|Nothing joins the two verbs `sold` and `closed`.//it sold|A second sentence cannot simply be put inside the "
         "first.//that it sold|`That` is already the subject of `sold`, so `it` must not be added.] old {what} [closed=>has closed|`Last {when}` "
         "is a finished time, so the simple past is needed.]",
         "`That` joins the clause to `shop` and is the subject of `sold`."),
        ("small hotel", {"what": "hotel|campsite|hostel", "a,b": "a pool/a gym|a shop/a cafe|a garden/a terrace"},
         "The {what} is small, ___ {a} and {b}.",
         "[but it has=>it has|Two complete sentences cannot be joined by a comma alone.//however it has|`However` cannot join two sentences after "
         "a comma.//but having|After `but`, a clause with a finite verb is needed.//despite it has|`Despite` is followed by a noun, not by a "
         "clause.]",
         "`But` joins the two clauses and shows the contrast."),
        ("call on arrival", {"who": "parcel|doctor|taxi", "verb": "call you|send a message|let you know"},
         "I will {verb} ___.",
         "[as soon as=>as soon|The full phrase is `as soon as`.//as soon that|The full phrase is `as soon as`.] the {who} [arrives=>will "
         "arrive|After `as soon as`, a future event is put in the present.//arrive|The subject `{who}` is singular.]",
         "The full phrase is `as soon as`, and a future event after it is put in the present."),
    )),
    Group("structure", "Medium", "Joining words that must not be doubled, and clauses inside clauses", (
        ("steep path", {"what": "path|stairway|road", "a": "steep|slippery|narrow"},
         "___ reached the top before noon.",
         "[Although=>Despite|`Despite` is followed by a noun, not by a clause.//However|`However` cannot join a clause to the rest of the "
         "sentence.] the {what} was {a}, [we=>but we|`Although` already shows the contrast, so `but` must not be added.] [easily=>easy|adverb]",
         "`Although` alone joins the two clauses."),
        ("long lecture", {"what": "lecture|film|concert"},
         "The {what} was ___ the end.",
         "[so=>such|`Such` stands before a noun; before `long` alone, `so` is needed.] long [that=>as|The pattern is `so ... that`.] several "
         "people [left=>leaving|The clause after `that` needs a finite verb.] before",
         "The pattern is `so ... that`, followed by a clause with a finite verb."),
        ("old machine", {"what": "machine|clock|tractor", "a": "old|noisy|rusty"},
         "The {what} is {a}, ___ ever.",
         "[but=>however|`However` cannot join two sentences after a comma.//nevertheless|`Nevertheless` cannot join two sentences after a comma.] "
         "it still [works=>working|The clause needs a finite verb.] as [well=>good|How something works is described with the adverb `well`.] as",
         "`But` joins the two clauses, and the adverb `well` describes `works`."),
        ("witness to an accident", {"who": "witness|passenger|farmer", "what": "car|van|truck"},
         "The {who} could not remember ___.",
         "how fast [the {what} was=>was the {what}|question] going or who [was driving=>were driving|`Who` is singular here, so the verb is "
         "`was`.//did drive|question]",
         "Indirect questions have the word order of a statement."),
        ("flooded road", {"what,a": "road/flooded|bridge/closed|tunnel/shut", "how": "train|ferry|bus"},
         "Because the {what} was {a}, ___.",
         "[we=>so we|`Because` already shows the reason, so `so` must not be added.] [had to=>must|`Must` does not go with a past event; its past "
         "is `had to`.] take a {how} that [was=>were|`That` stands for the singular `{how}`.] full",
         "`Because` alone joins the two clauses, and both are in the past."),
    )),
    Group("structure", "Hard", "Word order after a negative opening, and clauses inside a long sentence", (
        ("new lamp", {"what": "lamp|battery|filter"},
         "Not only ___, but it also costs less, which surprised everyone who had seen the advertisement.",
         "[does the new {what} last=>the new {what} lasts|After an opening `not only`, the verb comes before the subject, as in a question.//does "
         "the new {what} lasts|After `does`, the plain verb is needed.] [much=>more|double] longer [than=>then|than] the old one",
         "After an opening `not only`, the order is that of a question: `does ... last`."),
        ("phone call", {"meal": "dinner|lunch|breakfast", "what": "phone rang|doorbell rang|dog began to bark"},
         "No sooner ___, and nobody had the patience to get up again.",
         "[had we=>we had|After an opening `no sooner`, the verb comes before the subject, as in a question.] [sat=>sit|After `had`, the past "
         "participle `sat` is needed.] down to {meal} [than=>when|`No sooner` is paired with `than`.//then|`No sooner` is paired with `than`; "
         "`then` refers to time.] the {what}",
         "After an opening `no sooner`, the order is that of a question, and `than` follows."),
        ("open window", {"who": "caretaker|manager|guard"},
         "Only after the last visitor had left ___, even though it had been cold all evening.",
         "[did the {who} notice=>the {who} noticed|After an opening with `only after`, the verb comes before the subject, as in a question.//did "
         "the {who} noticed|After `did`, the plain verb is needed.] that one of the windows [had=>have|The subject is the singular `one`, and the "
         "event came before another in the past.//has|The window was opened before a past event, so the past perfect is needed.] been left open",
         "After an opening with `only after`, the order is that of a question: `did ... notice`."),
        ("fishing village", {"what": "village|bay|island", "who": "painters|shipbuilders|salt workers"},
         "The {what}, ___, now attracts thousands of visitors every summer because of its long sandy beach.",
         "[which was=>it was|A second sentence cannot simply be put inside the first.//which it was|`Which` is already the subject, so `it` must "
         "not be added.//was|Nothing joins this verb to the sentence.] once known only to a few {who} and [their=>there|`There` refers to a place; "
         "the possessive is `their`.] families",
         "`Which` joins the clause to `{what}` and is its subject."),
        ("forgotten bag", {"who": "doctor|plumber|musician", "what": "bag|umbrella|scarf"},
         "The {who} ___ not come back for it, although we have called twice this week.",
         "[whose=>who's|whose//which|`Which` cannot show possession before a noun.] {what} we found [lying=>laying|lie] on the stairs "
         "[has=>have|The subject is the singular `{who}`, not `stairs`.]",
         "`Whose` shows possession, and the subject of `has` is the singular `{who}`."),
    )),
)

CONCISION = (
    Group("concision", "Easy", "The same thing said twice", (
        ("postponed meeting", {"what": "meeting|lesson|match", "day": "Monday|Thursday", "why": "storm|strike|power cut"},
         "The {what} has been ___ the {why}.",
         "[postponed=>postponed later|`Postpone` already means `move to a later time`.] until {day} [because of=>because|Before a noun, `because "
         "of` is needed.//because of the reason of|`Because of` already gives the reason, so `the reason of` says it twice.]",
         "`Postpone` already contains the idea of `later`, and `because of` that of a reason."),
        ("garden table", {"what": "table|tray|box"},
         "We bought a {what} ___.",
         "that [was=>were|`That` stands for the singular `{what}`.] [square=>square in shape|`Square` is always a shape, so `in shape` adds "
         "nothing.] and very [heavy=>heavy in weight|`Heavy` already refers to weight.]",
         "`Square` already names a shape, and `heavy` already refers to weight."),
        ("repeated question", {"what": "question|address|number"},
         "Could you please ___?",
         "[repeat=>repeat again|`Repeat` already means `say again`.] [your=>you're|`You're` means `you are`; the possessive is `your`.] {what} "
         "more [clearly=>clear|adverb]",
         "`Repeat` already means `say again`."),
        ("return to the hotel", {"who": "visitors|climbers|musicians", "where": "hotel|camp|station"},
         "The {who} ___ yesterday evening.",
         "[returned=>returned back|`Return` already means `go back`.//have returned|`Yesterday evening` is a finished time, so the simple past is "
         "needed.] to the {where} [together=>together with each other|`Together` already means `with each other`.]",
         "`Return` already means `go back`."),
        ("opening hours", {"what": "exhibition|market|swimming pool"},
         "The {what} ___ except Monday.",
         "[opens=>open|The subject `{what}` is singular.] at 9 a.m. [every day=>each and every day|`Each` and `every` say the same thing "
         "twice.//in the morning every day|`A.m.` already means `in the morning`.]",
         "`A.m.` already means `in the morning`, and `every day` needs no second word for `every`."),
    )),
    Group("concision", "Medium", "Repetition and a mistake in grammar, both to be avoided", (
        ("match called off", {"what": "match|picnic|tour", "why": "strike|storm|power cut"},
         "The {what} was called off ___.",
         "[because of=>because|Before a noun, `because of` is needed.] the {why}, [which=>what|`What` cannot refer back to a noun such as "
         "`{why}`.] lasted [all day=>the whole entire day|`Whole` and `entire` say the same thing twice.]",
         "`Because of` stands before a noun, `which` refers back to it, and `all day` says everything once."),
        ("careful reply", {"who": "owners|parents|directors", "what": "offer|plan|request"},
         "The {who} ___.",
         "will [consider=>consider about|`Consider` takes its object directly, without `about`.] the {what} and [reply=>reply back|`Reply` already "
         "means `write or speak back`.//replying|After `will`, the second verb must match the plain verb `consider`.] within a week",
         "`Consider` takes its object directly, and `reply` already contains the idea of `back`."),
        ("sudden stop", {"what": "engine|music|machine"},
         "The {what} ___.",
         "stopped [suddenly=>sudden|adverb] and [started=>starting|The second verb must match `stopped`.] [again=>again once more|`Again` and "
         "`once more` say the same thing twice.] an hour later",
         "`Again` needs no second word with the same meaning, and the two verbs take the same form."),
        ("higher costs", {"what": "report|chart|letter", "it": "sales|costs|rents", "month": "May|January"},
         "The {what} ___.",
         "[shows=>show|The subject `{what}` is singular.] that {it} have [risen=>risen up higher|`Rise` already means `go up`.//rose|After `have`, "
         "the past participle `risen` is needed.] since {month}",
         "`Rise` already means `go up`, and `have` is followed by `risen`."),
        ("time to decide", {"when": "next week|on Monday|after lunch", "what": "offer|invitation|gift"},
         "We ___ {when}.",
         "[must=>must necessarily have to|`Must`, `necessarily` and `have to` say the same thing.] decide [whether=>weather|`Weather` means rain, "
         "wind and sunshine; the word for a choice is `whether`.] to [accept=>except|`Except` means `leaving out`; the verb for `take` is "
         "`accept`.] the {what}",
         "`Must` alone says that something is necessary."),
    )),
    Group("concision", "Hard", "Repetition hidden in long sentences, next to mistakes in form", (
        ("old factory", {"what": "factory|bakery|shipyard", "year": "1960|1948", "n": "ninety|forty"},
         "The {what}, ___, was sold last year after its owners had failed to find a new manager.",
         "which [was=>has been|`In {year}` is a finished time, so the simple past is needed.] built in {year} and [once=>once formerly|`Once` and "
         "`formerly` say the same thing twice.] [employed=>employing|`And` joins two verbs, and the second must be finite like `was built`.] {n} "
         "people",
         "`Once` alone refers to an earlier time, and both verbs are in the simple past."),
        ("tired nurses", {"who": "nurses|drivers|actors"},
         "The {who} ___ after working through the night for the third time in a single week.",
         "were [so=>too|`Too` cannot be followed by `that`; the pattern is `so ... that`.] [tired=>tired and fatigued|`Tired` and `fatigued` say "
         "the same thing twice.] that they all [asked for=>requested for|`Request` takes its object directly, without `for`.] a longer break",
         "`Tired` alone says it, and `ask` is followed by `for`."),
        ("book about whales", {"who": "author|scientist|sailor", "what": "whales|seals|dolphins"},
         "The {who}'s latest book, which took six years to write, ___ even to readers who know nothing about the subject.",
         "[describes=>describe|The subject is the singular `book`, not `years`.] the life of {what} in [detail=>full and complete detail|`Full` "
         "and `complete` say the same thing twice.] and [is=>being|`And` joins two verbs, and the second must be finite like `describes`.] of "
         "great interest",
         "The subject of both verbs is the singular `book`, and `in detail` says everything once."),
        ("narrow bridge", {"what": "bridge|street|gate", "for": "buses|trucks|tractors", "month": "May|January"},
         "The old {what} ___ {month}, so drivers have to take a longer route along the river.",
         "is [too=>to|`To` cannot stand before an adjective; `too` means `more than is possible`.] [narrow=>narrow in width|`Narrow` already "
         "refers to width.] for modern {for} and has been closed [since=>for|`For` goes with a length of time; a starting point takes `since`.]",
         "`Narrow` already refers to width, and `since` goes with a starting point."),
        ("refunds", {"who": "customers|members|guests", "what": "concert|tour|dinner"},
         "If the {what} is called off, ___ within ten days, without having to fill in a form.",
         "{who} who paid [in advance=>beforehand in advance|`Beforehand` and `in advance` say the same thing twice.] [will=>would|After `if` with "
         "the present, the main clause takes `will`.] have their money [returned=>returned back|`Return` already means `give back`.//return|The "
         "pattern `have something done` takes the past participle.]",
         "`In advance` and `returned` each say it once, and after `if` with the present the main clause takes `will`."),
    )),
)

CONDITIONALS = (
    Group("conditionals", "Easy", "Verb forms in everyday conditions", (
        ("eating indoors", {"what": "eat indoors|take the bus|stay at home"},
         "If it ___, we will {what}.",
         "[rains=>will rain|After `if`, a future event is put in the present, not in the future with `will`.//rained|With `will` in the main "
         "clause, `if` takes the present.] [on=>in|`On` is used with days of the week.] Saturday",
         "After `if`, a future event that may well happen is put in the present."),
        ("more time", {"what": "learn Italian|grow vegetables|play the piano"},
         "If I ___, I would {what}.",
         "[had=>have|With `would` in the main clause, `if` takes the past.//would have|`Would` belongs in the main clause, not after `if`.] as "
         "much free time [as you=>than you|A comparison that begins with `as` continues with `as`.//like you|A comparison that begins with `as` "
         "continues with `as`.]",
         "For an imagined present, `if` takes the past and the main clause `would`."),
        ("leaving now", {"where": "coast|airport|lake"},
         "If we ___ on the road to the {where}.",
         "[leave=>will leave|After `if`, a future event is put in the present, not in the future with `will`.] now, there [will=>would|After `if` "
         "with the present, the main clause takes `will`.] be [less=>fewer|Traffic is an amount, so `less` is needed.] traffic",
         "After `if` with the present, the main clause takes `will`."),
        ("melting chocolate", {"what": "chocolate|butter|cheese", "where": "in the sun|near the stove|by the heater"},
         "If you ___ {where}, it melts.",
         "[leave=>will leave|For something that is always true, `if` takes the present.//left|For something that is always true, `if` takes the "
         "present.] {what} [lying=>laying|lie]",
         "For something that is always true, both parts are in the present."),
        ("message for friends", {"who": "parents|cousins|sisters"},
         "If you ___ to call me.",
         "[see=>will see|After `if`, a future event is put in the present, not in the future with `will`.//saw|With an instruction in the main "
         "clause, `if` takes the present.] my {who} tomorrow, please [remind=>remember|To `remember` is to keep in mind; to make someone else "
         "remember is to `remind` them.] them",
         "After `if`, a future event is put in the present, and one person `reminds` another."),
    )),
    Group("conditionals", "Medium", "Imagined conditions in the present and the past", (
        ("finding a seat", {"what": "a better seat|a parking space|the entrance"},
         "If we ___ {what}.",
         "[had=>would have|`Would` belongs in the main clause, not after `if`.//have|For an imagined past, `if` takes the past perfect.] left "
         "earlier, we [would have=>had|The main clause of an imagined past takes `would have`.] found",
         "For an imagined past, `if` takes the past perfect and the main clause `would have`."),
        ("nearby bakery", {"what": "bakery|pool|library"},
         "If the {what} ___ more often.",
         "[were=>is|With `would` in the main clause, `if` takes the past.//would be|`Would` belongs in the main clause, not after `if`.] closer "
         "[to=>from|`Close` is followed by `to`.] my house, I would go there",
         "For an imagined present, `if` takes `were` and the main clause `would`."),
        ("dry garden", {"what": "garden|lawn|pond"},
         "The {what} ___ last month.",
         "would not [have dried=>have dry|`Would have` is followed by the past participle, which is `dried`.] out if it [had=>would "
         "have|`Would` belongs in the main clause, not after `if`.//has|For an imagined past, `if` takes the past perfect.] rained",
         "For an imagined past, `if` takes the past perfect and the main clause `would have`."),
        ("clear explanation", {"name": "Omar|Klara|Thabo", "what": "helped|agreed|waited"},
         "{name} would have {what} ___.",
         "if you [had=>would have|`Would` belongs in the main clause, not after `if`.//have|For an imagined past, `if` takes the past perfect.] "
         "explained the problem more [clearly=>clear|adverb]",
         "For an imagined past, `if` takes the past perfect."),
        ("ticket sales", {"what": "play|festival|concert", "day": "Friday|the weekend"},
         "___ {day}, the {what} will lose money.",
         "Unless more tickets [are=>will be|After `unless`, a future event is put in the present, not in the future with `will`.//are not|`Unless` "
         "already means `if not`, so `not` must not be added.] sold [by=>until|`By` names the latest time for something; `until` is for something "
         "that goes on.]",
         "`Unless` already means `if not`, and a future event after it is put in the present."),
    )),
    Group("conditionals", "Hard", "Conditions without `if`, and mixed times", (
        ("another path", {"who": "guide|farmer|ranger", "what": "path|road"},
         "Had the {who} ___, which was already under water by noon.",
         "not warned us in time, we [would have=>will have|The main clause of an imagined past takes `would have`.//had|The main clause of an "
         "imagined past takes `would have`.] [taken=>took|After `have`, the past participle `taken` is needed.] the lower {what}",
         "`Had the {who} not warned us` means `if the {who} had not warned us`, so the main clause takes `would have taken`."),
        ("another career", {"who": "sister|brother|cousin", "a,b": "medicine/a doctor|law/a lawyer|farming/a farmer"},
         "If my {who} ___ the five of us today, and nobody would have to go into town for advice.",
         "[had=>would have|`Would` belongs in the main clause, not after `if`.] studied {a} rather [than=>then|than] history, there "
         "[would=>will|The result is imagined, so the main clause takes `would`.] be {b} among",
         "An imagined past, `had studied`, is followed here by its imagined result in the present, `would be`."),
        ("help at night", {"what": "front desk|night desk|main office"},
         "Should ___, which is open day and night, even on public holidays.",
         "you [need=>will need|After an opening `should`, the plain verb is needed.] help during the night, do not hesitate [to "
         "call=>calling|`Hesitate` is followed by `to` and the plain verb.//for calling|`Hesitate` is followed by `to` and the plain verb.] the "
         "{what}",
         "`Should you need` means `if you need`, and `hesitate` is followed by `to` and the plain verb."),
        ("valley without a dam", {"what,where": "dam/valley|canal/plain|reservoir/district"},
         "Were it not for the old {what}, which was built by hand, ___.",
         "the whole {where} [would=>will|After `were it not for`, the main clause takes `would`.] be [completely=>complete|The word describes "
         "`dry`, so the adverb is needed.] dry by June and [many=>much|Farms can be counted, so `many` is needed.] farms would fail",
         "`Were it not for` introduces an imagined present, so the main clause takes `would`."),
        ("sinking boat", {"what": "boat|ferry|barge", "who": "captain|engineer|cook"},
         "The {what} ___, which had been growing slowly for several hours.",
         "would have [sunk=>sank|After `have`, the past participle `sunk` is needed.] if the {who} [had not=>would not have|`Would` belongs in the "
         "main clause, not after `if`.//has not|For an imagined past, `if` takes the past perfect.] noticed the leak",
         "For an imagined past, `if` takes the past perfect and the main clause `would have sunk`."),
    )),
)

GROUPS = (*IDIOM, *WORDS, *ADVERBS, *STRUCTURE, *CONCISION, *CONDITIONALS)
