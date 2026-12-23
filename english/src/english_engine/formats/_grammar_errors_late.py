"""Second versions of many error-identification sentences, turned round so that the mistake comes late.

Without them the answer would mostly be one of the first two letters. A version keeps the slots and the rule of the sentence with
the same name. A reason given as a single word stands for the sentence of that name in REASONS.
"""
from __future__ import annotations

import re

REASONS = {
    "although": "`Although` introduces a contrast.",
    "eventhough": "`Even though` introduces a strong contrast.",
    "because": "`Because` introduces the reason.",
    "since": "`Since` marks the starting point and goes with the present perfect.",
    "reason": "`Since` introduces the reason here.",
    "before": "`Before` shows which event comes second.",
    "beforeing": "`Before` is followed by the -ing form.",
    "ing": "After a preposition, the -ing form is needed.",
    "until": "`Until` marks the end of the waiting time.",
    "if": "`If` introduces the condition.",
    "with": "`With` is the correct preposition here.",
    "for": "`For` is used with a length of time.",
    "on": "`On` is used with days of the week.",
    "in": "`In` is the usual preposition here.",
    "to": "`To` is the correct preposition here.",
    "of": "`Of` is the correct preposition here.",
    "is": "`Is` agrees with the singular noun or pronoun before it.",
    "are": "`Are` agrees with the plural noun or pronoun before it.",
    "was": "`Was` agrees with the singular noun or pronoun before it.",
    "were": "`Were` agrees with the plural noun or pronoun before it.",
    "have": "`Have` agrees with the plural noun or pronoun before it.",
    "has": "`Has` agrees with the singular noun or pronoun before it.",
    "adverb": "This is an adverb, and it describes a verb, an adjective or a whole phrase.",
    "adjective": "This is an adjective, and it describes a noun in the sentence.",
    "frequency": "An adverb of frequency stands before the main verb.",
    "participle": "The past participle is the right form here.",
    "past": "The simple past fits a finished event.",
    "plain": "After a verb such as `can`, `will`, `would` or `should`, the plain form is needed.",
    "infinitive": "This pattern uses `to` and the plain verb.",
    "order": "This is the plain form of the verb, right for an instruction.",
    "even": "`Even` stands before the words it stresses.",
    "many": "This word goes with a plural noun.",
    "everyone": "This word is singular and means all the people.",
    "nobody": "This word already contains the negative, so the verb needs none.",
    "fixed": "This is part of a fixed phrase.",
    "already": "This adverb can stand between the parts of the verb.",
    "far": "This word can strengthen a comparative.",
    "comparative": "This is the correct comparative form.",
    "who": "`Who` refers to people.",
    "which": "`Which` refers to things.",
    "that": "`That` introduces a clause here.",
    "when": "`When` refers to a time.",
    "present": "After words such as `if`, `before` and `until`, the present is used for a future event.",
}

LATE = {
    "keys": "[Even though|eventhough] visitors [may borrow|plain] {it~them} [with|with] permission, the {key~keys} to the {door} "
            "[!{is~are}=>{is^are}] [kept|participle] in the {place}.",
    "timetable for everyone": "[Now that|`Now that` means `because this has happened`.] the [revised|adjective] {paper} [is|is] ready, everyone "
                              "in the two offices [!has=>have] [received|participle] a copy.",
    "clinic nurses": "[Although|although] the first {whom} [do not arrive|`Do not` agrees with the plural noun before it.] [until|until] eight, "
                     "the {who} at the end of our street [usually|frequency] [!{begins~begin}=>{begins^begin}] work [at|`At` is used with clock "
                     "times.] {hour}.",
    "learning skills": "[Regular|adjective] practice [makes|`Makes` agrees with the singular noun `practice`.] progress [much|far] easier, but "
                       "learning {skills} [!takes=>take] time [all the same|fixed].",
    "flood reports": "[Even though|eventhough] [nobody|nobody] [had asked|`Had asked` is right for something before a point in the past.] for "
                     "{it~them}, the {report~reports} on the {thing} [!{was~were}=>{was^were}] [published|participle] online.",
    "rising numbers": "[Since|since] the {what} [opened|past] [in|`In` is used with years.] 2019, the number of {who} [!has=>have] "
                      "[risen|participle] [steadily|adverb].",
    "noisy factory": "[Because|because] the {place} [operates|`Operates` agrees with the singular noun before it.] [all|`All night` needs no "
                     "preposition.] night, a number of {who} [!have=>has] [complained|participle] [about|`Complain about` is the correct "
                     "combination.] the noise.",
    "cost of tickets": "[So far|`So far` goes with the present perfect.] this year, [although|although] wages [have|have] risen, the cost of the "
                       "{thing} [!has=>have] [fallen|participle] [sharply|adverb].",
    "under the warehouse": "[According to|`According to` is the correct phrase for naming a source.] a map [drawn|participle] [in|`In` is used "
                           "with years.] 1850, beneath the stone floors of the old {place} [!{lies~lie}=>{lies^lie}] {a brick tunnel~two brick "
                           "tunnels} [that|that] [once|`Once` means `at some time in the past`.] carried {what} to the docks.",
    "rare visitors": "[Even|even] [in|in] the [busiest|`Busiest` is the correct superlative of `busy`.] months, only rarely "
                     "[!{does~do}=>{does^do}] {a visitor~visitors} [to|`A visitor to` a place is the correct combination.] the {place} leave "
                     "without [trying|ing] the local {what}.",
    "broken pump": "[Please|`Please` can stand before an instruction.] [be|order] [patient|adjective], because one of the three {thing} that "
                   "serve the upper floors of the building [!has=>have] [stopped|participle] [working|`Stop working` means to work no longer.].",
    "missed sign": "[Because|because] it [was|was] [partly|adverb] hidden by a large tree, the {who} did not [!see=>saw] the {what} "
                   "[until|until] it was [too|`Too late` is the usual phrase.] late.",
    "visitor badges": "[Even if|`Even if` introduces an extreme case.] their visit [is|is] [short|adjective], all {who} must [!wear=>to "
                      "wear//wearing] a badge [while|`While` introduces the time during which something is true.] they are [inside|`Inside` "
                      "needs no `of` after it.] the {place}.",
    "alarm at work": "[Although|although] [most|`Most of them` is a correct phrase.] of them [were|were] busy when the fire alarm rang, the "
                     "{who} [!left=>leave//have left] the {place} [quickly|adverb] and waited [in|in] the yard.",
    "three reports": "[Even though|eventhough] the year [is|is] [only|`Only` stands before the words it limits.] half over, {who} has "
                     "[!written=>wrote] three {what}, and all of them [are|are] [available|adjective] online.",
    "bakers' plans": "[Although|although] the hours [are|are] [long|adjective], the two {who} enjoy [!working=>to work] [with|with] "
                     "[local|adjective] {with}.",
    "railway career": "[Nearly|`Nearly everyone` is a correct phrase.] everyone [in|in] the main office [knows|`Knows` agrees with the singular "
                      "`everyone`.] {who}, who [!has worked=>works//is working] [for|`Work for` an employer is the correct combination.] the "
                      "{firm} since {year}.",
    "bridge on time": "[If|if] the weather [stays|present] [dry|adjective], the {who} [!will have completed=>have completed//completed] the "
                      "{what} by next {month}, [as|`As` introduces a comment here.] [planned|participle].",
    "postponed launch": "[Because|because] the software [had|`Had` with a past participle places this before another past event.] not been "
                        "[tested|participle] [properly|adverb], the {who} suggested [!postponing=>to postpone] the {what} [until|until] the "
                        "[following|`Following` is an adjective meaning `next`.] month.",
    "meeting the author": "[After|`After` shows which event comes first.] [reading|ing] [several|many] of the books, the {who} are looking "
                          "forward to [!meeting=>meet] the {whom} [in person|fixed] [on|on] Friday.",
    "furniture kit": "[Even though|eventhough] the instructions [were|were] [badly|adverb] [written|participle], {who} managed [!to "
                     "assemble=>assembling] the {what} [in|`In` with a length of time says how long something took.] an hour.",
    "late inspectors": "[Without|`Without` is followed by the -ing form.] [telling|ing] [anyone|`Anyone` is right after the negative idea in "
                       "`without`.] where the files were, the manager [!had already left=>has already left] [for|`Leave for` a place is the "
                       "correct combination.] the airport by the time the {who} reached the {place}.",
    "old mill": "[Now|adverb] [converted|participle] [into|`Convert into` is the correct combination.] {now}, the old {what}, which [!was "
                "built=>has been built] in {year}, [still|`Still` means `up to now` and stands before the verb.] [attracts|`Attracts` agrees "
                "with the singular subject.] visitors.",
    "missing documents": "[Although|although] the {who} [insist|`Insist` agrees with a plural subject.] [that|that] nobody [entered|`Entered` "
                         "takes a direct object, without `into`.] the building, the {what} appear to have been [!stolen=>stole] [during|`During` "
                         "is followed by a noun phrase.] the night.",
    "back in the village": "[It|`It` prepares for the clause with `that`.] [is|is] [hardly|`Hardly` means `almost not`.] surprising that, having "
                           "[!spent=>spend//spending] [many|many] years [abroad|`Abroad` is an adverb and needs no preposition.], {who} finds "
                           "life in {place} difficult.",
    "storeroom keys": "[Before|beforeing] [leaving|ing] [early|`Early` is an adverb here and never takes -ly.] on Friday, the {who} gave {name} "
                      "and [!me=>I] the keys [to|`The keys to` a room is the correct combination.] the storeroom.",
    "shared office": "[Even though|eventhough] we [rarely|frequency] [work|`Work` agrees with `we`.] on the same projects, {name} and [!I=>me] "
                     "have shared an office [for|for] {n} years.",
    "helpful nurse": "[Luckily|`Luckily` is an adverb commenting on the whole sentence.], I [spoke|past] [to|`Speak to` a person is a correct "
                     "combination.] the {who} [!who=>which] answered the phone [when|when] you [called|past].",
    "early closing": "[Because|because] the {thing} [needs|`Needs` agrees with the singular noun before it.] [urgent|adjective] repairs, the "
                     "{what} will close [!its=>it's] doors [early|`Early` is an adverb here and never takes -ly.] [on|on] Friday.",
    "festival costumes": "[With|with] [very|`Very` strengthens the word after it.] [little|`Little` is used with things that cannot be counted, "
                         "such as money.] money, the {who} made the costumes [!themselves=>itself] and [wore|past] them "
                         "[proudly|adverb] at the {season} festival.",
    "machine manuals": "[So that|`So that` introduces a purpose.] nobody [has|has] [to search|infinitive] for it, each {what} has [!its=>their] "
                       "own manual [in|in] the {place} [beside|`Beside` means `next to`.] the door.",
    "two designs": "[Although|although] [few|many] people [agreed|past] with us, I still think, between you and [!me=>I], that the first {what} "
                   "[was|was] [considerably|far] better.",
    "prize novel": "[On|on] Tuesday [evening|The part of the day follows the name of the day.], the {place} [will welcome|`Will welcome` fits "
                   "the future time.] the {who} [!whose=>who's] {what} won the prize [last|`Last year` needs no preposition.] year.",
    "busy kitchen": "[Because|because] the {place} [would be|`Would be` is the future seen from a point in the past.] [unusually|adverb] busy, "
                    "the {who} asked {name} and [!her=>she] [to arrive|infinitive] [early|`Early` is an adverb here and never takes -ly.].",
    "single invitation": "We [were|were] [both|`Both` refers to the two people.] [surprised|`Surprised` describes how people feel.] that only "
                         "one {what} arrived, because the invitation was addressed to my {who} and [!me=>I].",
    "cold lake": "[Even|even] [in|`In` is used with months and seasons.] {month}, [nobody|nobody] swims in the {what}, [!whose=>which its//that "
                 "its] water [comes|`Comes` agrees with the singular noun `water`.] [from|`Come from` is the correct combination.] melting snow.",
    "good guide": "[Everyone|everyone] [agreed|past] [that|that] our guide was {a}, cheerful and [!knowledgeable=>knew a lot], [so|`So` "
                  "introduces the result.] the {what} [seemed|past] short.",
    "free evenings": "[Even though|eventhough] [there|`There` introduces the noun that follows.] is [rarely|`Rarely` stands after the verb "
                     "`is`.] time for all three, {name} likes to read, to {a} and [!to cook=>cooking] [in|in] the evenings.",
    "mountain road": "[Especially|adverb] [in|`In` is used with seasons.] winter, [when|when] ice [covered|past] most of the bends, the {what} "
                     "was {a}, steep and [!dangerous=>a danger//dangerously].",
    "beach volunteers": "[Before|before] the rain [began|`Began` is the simple past of `begin`.], [nearly|`Nearly` can stand before a number.] "
                        "forty volunteers cleaned the {place}, [!planted=>planting] thirty trees and painted the {what} [with|with] "
                        "[great|adjective] care.",
    "ticket booking": "[Although|although] popular {what} [often|frequency] [sell|`Sell` agrees with the plural noun `{what}`.] out, people can "
                      "either book tickets online or [!buy=>buying//to buy] them [at|`At the door` is the usual phrase.] the door.",
    "booking software": "[Most|`Most` stands directly before the noun.] {who} in the area [have|have] [already|already] adopted the new {what}, "
                        "which is cheap to install, easy to use and [!simple to update=>updating is simple].",
    "respected editor": "[Among|`Among` is used for a group of more than two.] [younger|comparative] {whom}, the {who} is [widely|adverb] "
                        "respected for being fair, for meeting deadlines and [!for giving=>gives] [clear|adjective] advice.",
    "bridge notice": "[Even though|eventhough] it [is|is] [too|`Too` before an adjective means `more than is good`.] small to read, the notice "
                     "explains why the {what} was closed, when it will reopen and [!how {who} can avoid=>{who} avoiding] the area [in the "
                     "meantime|fixed].",
    "small leaks": "[As|`As` introduces a comment here.] the {who} of the building [have|have] [recently|already] discovered, to ignore a small "
                   "{what} is [!to invite=>inviting] a [much|far] [larger|comparative] problem.",
    "summit routes": "[Although|although] it [is|is] [also|`Also` stands after the verb `is`.] the shortest, the {side} path is the "
                     "[!steepest=>steeper//most steepest] of all the routes [to|to] the {what}.",
    "clear maps": "[Because|because] it [shows|`Shows` agrees with `it`.] every footpath [clearly|adverb], the second {what} is [!better=>more "
                  "better] than the first [for|`For` shows who the opinion concerns.] {who}.",
    "short meeting": "Everyone [was|was] [able|adjective] [to leave|infinitive] early because today's {what} was not as long [!as=>than] "
                     "yesterday's.",
    "this year's harvest": "[Because|because] the weather [was|was] [much|far] better, the {what} this year was almost twice as large "
                           "[!as=>than] last year's.",
    "hard worker": "[Even though|eventhough] everyone [in|in] the group [has|has] improved, no other {who} works as hard [!as=>than//like] "
                   "{name}, [who|who] often [stays|`Stays` agrees with the singular subject.] late.",
    "quiet hotel": "[Although|although] its rooms [are|are] [far|far] quieter, the {what} is no more expensive [!than=>as//then] the one we "
                   "[used|past] [last|`Last year` needs no preposition.] year.",
    "second edition": "[Even though|eventhough] it [was|was] [written|participle] in a hurry, the second {what} of the manual is as [!clear "
                      "as=>clear], [if|`If not` here means `perhaps even`.] not clearer than, the first.",
    "marine biology": "[Although|although] nobody at home [knows|`Knows` agrees with the singular `nobody`.] [much|`Much` is right for an amount "
                      "after a negative word.] about it, {name} is interested [!in=>on//for] {what} and hopes [to study|infinitive] it [at|`At` "
                      "is a correct preposition with `college`.] college.",
    "loud crowd": "[Even though|eventhough] the noise [of|`The noise of` something is the correct combination.] the crowd in the {place} "
                  "[made|past] it hard to hear, the passengers were listening [!to=>at//on] the {what} [in|`In silence` is a fixed phrase.] "
                  "silence.",
    "tool kit": "[Kept|participle] [in|in] a [small|adjective] box, the {what} consists [!of=>from//in] {n} tools, each of [which|After a "
                "preposition, `which` is used for things.] [has|`Has` agrees with the singular `each`.] its own place.",
    "fear of heights": "[Even though|`Even though` introduces a strong contrast.] they [know|`Know` agrees with the plural `they`.] [that|that] "
                       "the danger is small, [many|many] {who} are afraid [!of=>from] {what}.",
    "noise rules": "[If|if] it [wants|`Wants` agrees with `it`.] [to avoid|infinitive] a fine, the {who} must comply [!with=>to] the new {what} "
                   "rules [from|`From` marks the starting point.] next year.",
    "acting head": "[Having|`Having` with a past participle shows an earlier action.] [led|`Led` is the past participle of `lead`.] it "
                   "[twice|`Twice` is the correct word for `two times`.] while the director was away, {name} is capable [!of running=>to run] "
                   "the {what} [alone|`Alone` is an adverb here.].",
    "park plan": "[Because|because] it [would remove|plain] the only {what} [within|`Within walking distance` is a fixed phrase.] walking "
                 "distance, the {who} object [!to=>at//against] the plan [for|`A plan for` something is the correct combination.] a "
                 "[new|adjective] office block.",
    "paying for the meal": "[Although|although] the host [had|`Had` with a past participle places this before another past event.] already "
                           "[offered|participle] to do so, the {who} insisted [!on paying=>to pay] for the {what}.",
    "snow at the depot": "[Many|many] {who} [had to|`Had to` is the past of `must`.] [walk|`Had to` is followed by the plain form `walk`.] to "
                         "work that morning, because the heavy {what} prevented the buses [!from leaving=>to leave] the depot [on time|fixed].",
    "two trials": "[Because|because] it [had|`Had` with a past participle places this before another past event.] involved [far|far] fewer "
                  "{who}, the second {what} produced results that were not consistent [!with=>to//of] [those|`Those` stands for the plural "
                  "`results`.] of the first.",
    "strike and trains": "[Before|before] they [travel|`Travel` agrees with the plural `they`.], passengers [should|`Should` is followed by the "
                         "plain verb.] check the timetable, [although|although] the {what} will not [!affect=>effect] {who} [in|in] the north.",
    "bags in the hall": "[While|`While` introduces the time during which something was happening.] they [were|were] [having|`Having` completes "
                        "the past continuous.] lunch, the {who} left [!their=>there//they're] {what} in the hall, [and|`And` joins two events in "
                        "order.] [nobody|nobody] moved them.",
    "quiet shop": "[Even though|eventhough] the weather [was|was] [fine|adjective], there were [!fewer=>less] {who} [in|in] the {what} today "
                  "[than|`Than` follows a comparative.] yesterday.",
    "reason for delay": "[As|`As` introduces a comment here.] the report [clearly|adverb] [shows|`Shows` agrees with the singular noun "
                        "`report`.], the [!principal=>principle] reason [for|`Reason for` something is the correct combination.] the {what} "
                        "[was|was] a shortage of {of}.",
    "rent in April": "[Although|although] [few|many] tenants [can|`Can` is followed by the plain verb.] afford to pay more, the {who} has "
                     "decided to [!raise=>rise] the rent [in|`In` is used with months.] {month}.",
    "lost letters": "[When|when] the {place} [flooded|past], [nobody|nobody] noticed at first that a large [!number=>amount] of {what} were "
                    "damaged [by|`By` names the cause in the passive.] the water.",
    "returned goods": "[If|if] they [are|are] [brought|`Brought` is the past participle of `bring`, needed for the passive.] in before noon, the "
                      "{who} will [!accept=>except] {what} [every|`Every` is followed by a singular noun.] weekday.",
    "sleeping dog": "[Even though|eventhough] it [usually|frequency] [sleeps|`Sleeps` agrees with `it`.] indoors, the {what} has been "
                    "[!lying=>laying] {where} [since|since] noon.",
    "two prizes": "[Having|`Having` with a past participle shows an earlier action.] [trained|participle] [for|for] {for}, {a} and {b} won the "
                  "first and second prizes [!respectively=>respectfully].",
    "light and pain": "[Even|even] [on|`On` is used with days.] days [when|when] the headache is mild, some patients are so "
                      "[!sensitive=>sensible] to {what} that they [must|`Must` is followed by the plain verb.] {a}.",
    "film before the lecture": "Guests [should|`Should` is followed by the plain verb.] arrive [no|`No later than` is a fixed phrase.] later "
                               "[than|`Than` follows the comparative `later`.] six, because the {what} will be [!preceded=>proceeded] by a {a}.",
    "storm at sea": "[Although|although] the sea [was|was] [still|`Still` means `up to now` and stands after `was`.] calm, the {who} lowered the "
                    "sails, with the {what} now [!imminent=>eminent].",
    "fluent Spanish": "[Because|because] the family [lived|past] [abroad|`Abroad` is an adverb and needs no preposition.] for {n} years, {name} "
                      "speaks {lang} [!fluently=>fluent] and [reads|`Reads` agrees with the singular subject.] it [without|`Without difficulty` "
                      "is a correct phrase.] difficulty.",
    "soup on the stove": "[Even though|eventhough] it [is|is] [still|`Still` means `up to now` and stands after `is`.] too hot to eat, the "
                         "{what} smells [!delicious=>deliciously].",
    "tent instructions": "[Even|even] [for|`For` shows who the opinion concerns.] {who} [who|who] have never put one together before, the "
                         "instructions for the {what} are [!easy=>easily] to [follow|`To` is followed by the plain form of the verb.].",
    "engine since March": "[Since|since] it [was|was] [repaired|participle] in {month}, the {what} has been running [!well=>good] and "
                          "[using|`Using` shares the words `has been`.] [less|`Less` is used with things that cannot be counted, such as fuel.] "
                          "fuel.",
    "sensible proposal": "[Although|although] the {who} [have|have] not [yet|`Yet` goes with a negative and the present perfect.] seen the full "
                         "costs, the {what} seems [!reasonable=>reasonably].",
    "dry spring": "[In|`In` is used with months.] September, the reservoir [was|was] [only|`Only` stands before the words it limits.] half full, "
                  "because the {what} was [!unusually=>unusual] dry.",
    "wrapped bandage": "[To protect|`To` with the plain verb shows the purpose.] the {part} [without|`Without` is followed by the -ing form.] "
                       "[stopping|ing] the flow of blood, the {what} must be [!carefully=>careful] wrapped [around|`Around` shows the position.] "
                       "it.",
    "early finish": "[Because|because] the {what} [had|`Had to` is the past of `must`.] [to be|infinitive] ready by Friday, the {who} worked "
                    "[!hard=>hardly] [all|`All week` needs no preposition.] week.",
    "greenhouse at night": "[Because|because] the {a} [are|are] [easily|adverb] damaged by cold, the temperature inside the {what} must remain "
                           "[!constant=>constantly] [throughout|`Throughout` means `during the whole of`.] the night.",
    "late bus": "{name} [arrived|past] [in time|`In time for` something is the correct combination.] for the {why} and answered [every|`Every` "
                "is followed by a singular noun.] question [well|adverb], [!although=>despite] the {what} was late.",
    "icy road": "The {who} [opened|past] an hour [later|comparative] [than|`Than` follows a comparative.] usual [!because=>because of] the "
                "{what} was {a}.",
    "cold soup": "{name} [sent|`Sent` is the simple past of `send`.] the {what} [back|`Send back` is a correct combination.] [to|`To` shows the "
                 "direction.] the kitchen because it was neither hot [!nor=>or//and] {b}.",
    "hotel extras": "[Every|`Every` is followed by a singular noun.] evening, guests [can stay|plain] [until|until] ten, as the hotel has both "
                    "{a} [!and=>or] {b}.",
    "popular tram": "[Most|`Most` stands directly before the noun.] people [now|adverb] [prefer|`Prefer` agrees with the plural noun `people`.] "
                    "the {what}, which is not only cheaper [!but also=>and also] [much|far] [quieter|comparative] than the {other}.",
    "roof decision": "[Since|reason] [both|`Both` goes with a plural noun and means two.] options [are|are] expensive, the {who} have not "
                     "decided whether to repair the {what} [!or=>nor] replace it [entirely|adverb].",
    "heavy box": "[Nobody|nobody] [had|`Had` with a past participle places this before another past event.] [warned|participle] us that the "
                 "{what} was so heavy [!that=>as//than] it [took|`Took` is the simple past of `take`.] three people to move it to the {place}.",
    "second shop": "The {who} [opened|past] a second {what} [within|`Within a year` means `in less than a year`.] a year of [starting|ing], "
                   "despite [!having=>they had] very [little|`Little` is used with things that cannot be counted, such as money.] money.",
    "lights go out": "[According to|`According to` is the correct phrase for naming a source.] the [local|adjective] paper, [which|which] "
                     "described the evening, no sooner had the {who} begun [!than=>that//then] the lights [went|`Went` is the simple past of "
                     "`go`.] out.",
    "match tomorrow": "The {what} [will be|`Will be` is right in the main clause for a future result.] [moved|participle] [to|`To` shows the "
                      "direction.] the sports hall if it [!rains=>will rain] tomorrow, [although|although] few people [expect|`Expect` agrees "
                      "with the plural noun `people`.] rain.",
    "door button": "Please [stand|order] [back|`Stand back` is a correct combination.], [because|because] the {what} [!opens=>opened] "
                   "[automatically|adverb] if you press the {col} button.",
    "missing parcel": "We [will|`Will` is right in the main clause for a future result.] [have|plain] [to ask|infinitive] for our money back "
                      "unless the {what} [!arrives=>will arrive] {when}.",
    "hotel advice": ("[Because|because] prices [usually|frequency] [rise|`Rise` takes no object and agrees with the plural noun `prices`.] in "
                     "{season}, I would book the {what} [soon|`Soon` is an adverb saying when.] if I [!were=>would be] you.", "I would book"),
    "start of the meeting": "Please [take|order] a seat [and|`And` joins two instructions.] [help|order] yourself to coffee; we will start the "
                            "{what} when {name} [!arrives=>will arrive].",
    "Sunday deliveries": "[Even though|eventhough] it [is|is] [already|`Already` stands after the verb `is`.] busy, the {who} [!could "
                         "deliver=>can deliver//will deliver] orders [on|on] Sundays if it had more {what}.",
    "cracked pipe": "The {place} would not [have|plain] [flooded|participle] [during|`During` is followed by a noun phrase.] the storm last week "
                    "if the {what} [!had been=>would have been] [checked|participle] in spring.",
    "guide's languages": "The {firm} would [probably|already] [need|plain] [fewer|`Fewer` is used with things that can be counted.] interpreters "
                         "if the {who} [!spoke=>speaks] {lang}.",
    "spare battery": "[Although|although] the weather [was|was] [getting|`Getting` completes the past continuous.] worse, {name} would not have "
                     "turned back if the group [!had brought=>would have brought] a {what}.",
    "fuel at sea": "The {what} would not [have|plain] [run|`Run` is also the past participle, needed after `have`.] out so [far|`Far from` a "
                   "place is the correct combination.] from land had the {who} [!checked=>checking//checks] the fuel [before|beforeing] leaving.",
    "alarm instructions": "Please [leave|order] the building [by|`Leave by` an exit is a correct combination.] the [nearest|`Nearest` is the "
                          "superlative, right for one out of many.] exit should the {what} [!sound=>sounds//sounded] [during|`During` is "
                          "followed by a noun phrase.] the performance.",
    "copper price": "[Several|many] small mines [would|`Would` is right for an imagined result.] [have|plain] to close within {n} were the price "
                    "of {what} [!to fall=>falls//fell] [sharply|adverb].",
}
_REASON = re.compile(r"\|(\w+)\]")


def late_version(name: str, anchor: str) -> tuple[str, str] | None:
    """The turned-round sentence with its reasons written out, and the words that prove the mistake."""
    if name not in LATE:
        return None
    entry = LATE[name]
    text, anchor = entry if isinstance(entry, tuple) else (entry, anchor)
    return _REASON.sub(lambda m: f"|{REASONS[m[1]]}]", text), anchor
