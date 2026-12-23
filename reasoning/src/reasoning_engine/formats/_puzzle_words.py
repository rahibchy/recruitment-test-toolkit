"""Settings for the logic puzzles. All people, places, ships and works named here are made up."""

PEOPLE = ("Ada Amir Anya Bela Bruno Bilal Carla Chen Dina Dmitri Elif Emeka Esther Farid Freya Goran Grace Hana Hugo Ines Ivan Jia Jonas "
          "Karin Kofi Lars Leila Mateo Mina Nadia Noah Olga Omar Pavel Priya Ravi Rosa Sara Sven Tariq Tessa Uma Vera Victor "
          "Wen Yara Yusuf Zane").split()
SHIPS = "Albatross Breeze Comet Dolphin Falcon Gull Heron Juno Kestrel Lark Meteor Nautilus Osprey Petrel Seagull Tern Voyager".split()
TITLES = ("Autumn Bridges Carnival Daybreak Embers Footprints Gardens Harbour Islands Journey Lanterns Midnight Orchard Rainfall "
          "Shadows Tides Winter").split()
PLACES = "Arlby Benholt Corvane Dunmere Elstow Farrow Glenby Hollin Ivesby Kelmar Lorden Marwick Norvale Ostrand Pelham Rusken Tarvik".split()
PLANTS = "Aloe Basil Clover Dill Fennel Hyssop Ivy Jasmine Lavender Mint Oregano Parsley Rosemary Sage Thyme Verbena".split()
PROJECTS = "Amber Basalt Cedar Delta Ember Flint Granite Hazel Indigo Juniper Lotus Maple Nimbus Onyx Pebble Quartz Sable Topaz Walnut".split()
DISHES = "Biryani Couscous Dhal Falafel Goulash Hummus Jambalaya Kedgeree Lasagne Moussaka Paella Ratatouille Stroganoff Tagine".split()


def act(bare: str, third: str) -> dict:
    """The forms of a verb: Ana speaks, Ana does not speak, Ana could speak, two people speak."""
    return {"is": third, "not": f"does not {bare}", "be": bare, "are": bare}


def done(past: str) -> dict:
    return {"is": f"is {past}", "not": f"is not {past}", "be": f"be {past}", "are": f"are {past}"}


BE = {"is": "is", "not": "is not", "be": "be", "are": "are"}
WHO = {"unit": "person", "units": "people", "who": "who", "names": PEOPLE}


def things(unit: str, units: str, names: list) -> dict:
    return {"unit": unit, "units": units, "kind": (unit, units), "who": "that", "names": names}


# "{N}" is the number of names as a capitalised word, "{n}" the same in small letters
ORDER = [
    dict(id="talks", setup="{N} researchers are giving talks at a conference on clean water, one after another", verb=act("speak", "speaks"), **WHO),
    dict(id="village visits", setup="A health officer visits {n} villages in one week, one after another", verb=done("visited"),
         **things("village", "villages", PLACES)),
    dict(id="picture repairs", setup="A museum is restoring {n} paintings, one after another", verb=done("restored"),
         **things("painting", "paintings", TITLES)),
    dict(id="ferries", setup="{N} ferries arrive at a harbour one morning, one after another", verb=act("arrive", "arrives"),
         **things("ferry", "ferries", SHIPS)),
    dict(id="hill race", setup="{N} runners finish a hill race, one after another, with no ties", verb=act("finish", "finishes"), **WHO),
    dict(id="job interviews", setup="{N} candidates are interviewed for a post at a library, one after another", verb=done("interviewed"), **WHO),
    dict(id="concert songs", setup="A choir performs {n} songs at a concert, one after another", verb=done("performed"),
         **things("song", "songs", TITLES)),
    dict(id="grant reviews", setup="A panel reviews {n} research projects, one after another", verb=done("reviewed"),
         **things("project", "projects", PROJECTS)),
    dict(id="auditions", setup="{N} musicians audition for a youth orchestra, one after another", verb=act("audition", "auditions"), **WHO),
    dict(id="cooking class", setup="{N} dishes are cooked in a demonstration class, one after another", verb=done("cooked"),
         **things("dish", "dishes", DISHES)),
    dict(id="rope bridge", setup="{N} hikers cross a narrow rope bridge, one after another", verb=act("cross", "crosses"), **WHO),
    dict(id="broadband", setup="{N} villages are connected to a new broadband network, one after another", verb=done("connected"),
         **things("village", "villages", PLACES)),
]

LINE = [
    dict(id="photograph", setup="{N} friends stand side by side in a photograph", seen="as seen by someone looking at the photograph", **WHO),
    dict(id="windowsill", setup="{N} potted plants stand in a row on a windowsill", seen="as seen from inside the room",
         **things("plant", "plants", PLANTS)),
    dict(id="gallery wall", setup="{N} paintings hang side by side on a gallery wall", seen="as seen by someone facing the wall",
         **things("painting", "paintings", TITLES)),
    dict(id="moored boats", setup="{N} boats are moored side by side at a quay", seen="as seen from the quay", **things("boat", "boats", SHIPS)),
    dict(id="bookshelf", setup="{N} novels stand side by side on a shelf", seen="as seen by someone facing the shelf",
         **things("novel", "novels", TITLES)),
    dict(id="exam desks", setup="{N} students sit side by side in the front row of an exam hall", seen="as seen by the supervisor facing them",
         **WHO),
    dict(id="food stalls", setup="{N} cooks run food stalls side by side along one wall of a market hall",
         seen="as seen by the customers facing them", **WHO),
    dict(id="fabric samples", setup="{N} fabric samples lie side by side on a table", seen="as seen by the designer looking at them",
         **things("sample", "samples", PROJECTS)),
]

ROUND = [
    dict(id="dinner table", setup="{N} friends sit around a circular table", verb=act("sit", "sits"), **WHO),
    dict(id="board game", setup="{N} players sit in a circle around a board game", verb=act("sit", "sits"), **WHO),
    dict(id="campfire tents", setup="{N} hikers camp in tents that stand in a circle around a fire, one hiker in each tent",
         verb=act("camp", "camps"), **WHO),
    dict(id="fountain beds", setup="{N} herbs are planted in a circle of small beds around a fountain, one in each bed", verb=BE,
         **things("herb", "herbs", PLANTS)),
    dict(id="drum circle", setup="{N} drummers sit in a circle", verb=act("sit", "sits"), **WHO),
    dict(id="lake cabins", setup="{N} guests stay in cabins that stand in a circle around a small pond, one guest in each cabin",
         verb=act("stay", "stays"), **WHO),
    dict(id="buffet dishes", setup="{N} dishes are set out in a circle on a round buffet table", verb=BE, **things("dish", "dishes", DISHES)),
]

ROWS = [
    dict(id="team photograph", setup="{N} colleagues stand in two rows of three for a photograph", rows=("back", "front"), over="directly behind",
         seen="as seen by the photographer", **WHO),
    dict(id="seed trays", setup="{N} herbs are growing in trays on two shelves, three on the upper shelf and three on the lower shelf",
         rows=("upper", "lower"),
         over="directly above", seen="as seen by someone facing the shelves", **things("herb", "herbs", PLANTS)),
    dict(id="picture grid", setup="{N} paintings hang on a wall in two rows of three", rows=("upper", "lower"), over="directly above",
         seen="as seen by someone facing the wall", **things("painting", "paintings", TITLES)),
    dict(id="hotel rooms", setup="{N} guests stay in the six rooms of a small hotel, which form two rows of three on its front wall",
         rows=("upper", "lower"),
         over="directly above", seen="as seen by someone facing the hotel", **WHO),
    dict(id="rock samples", setup="{N} rock samples lie in a display case with two rows of three", rows=("upper", "lower"), over="directly above",
         seen="as seen by a visitor facing the case", **things("sample", "samples", PROJECTS)),
    dict(id="minibus seats", setup="{N} hikers sit in the last two rows of a minibus, three in each row", rows=("rear", "forward"),
         over="directly behind",
         seen="as seen by the passengers, who all face forward", **WHO),
]

SELECT = [
    dict(id="beach clean-up", of="volunteers", aim="to lead a beach clean-up", **WHO),
    dict(id="menu", of="dishes", aim="for the menu of a village fair", **things("dish", "dishes", DISHES)),
    dict(id="herb garden", of="herbs", aim="for a small school garden", **things("herb", "herbs", PLANTS)),
    dict(id="exhibition", of="paintings", aim="for a touring exhibition", **things("painting", "paintings", TITLES)),
    dict(id="project funding", of="projects", aim="for funding by a science trust", **things("project", "projects", PROJECTS)),
    dict(id="radio playlist", of="songs", aim="for a radio programme", **things("song", "songs", TITLES)),
    dict(id="expedition", of="climbers", aim="for a mountain expedition", **WHO),
    dict(id="soil survey", of="villages", aim="for a soil survey", **things("village", "villages", PLACES)),
    dict(id="quiz team", of="students", aim="for a quiz team", **WHO),
    dict(id="regatta", of="boats", aim="for a regatta", **things("boat", "boats", SHIPS)),
    dict(id="jury", of="photographers", aim="to judge a photography prize", **WHO),
]

# at: "Ana {at}" with {g} for the group; same / apart: "Ana and Ben {same}"
GROUP = [
    dict(id="sports day teams", setup="{N} colleagues are divided among {k} teams for a sports day", groups=["red team", "blue team", "green team"],
         at="is in the {g}", out="is not in the {g}", be="be in the {g}", same="are in the same team", apart="are in different teams",
         kind=("colleague", "colleagues"), **WHO),
    dict(id="hospital shifts", setup="{N} nurses are assigned to {k} shifts", groups=["morning shift", "afternoon shift", "night shift"],
         at="is on the {g}", out="is not on the {g}", be="be on the {g}", same="are on the same shift", apart="are on different shifts",
         kind=("nurse", "nurses"), **WHO),
    dict(id="gallery rooms", setup="{N} paintings are hung in {k} rooms of a gallery", groups=["north room", "south room", "west room"],
         at="is in the {g}", out="is not in the {g}", be="be in the {g}", same="are in the same room", apart="are in different rooms",
         **things("painting", "paintings", TITLES)),
    dict(id="craft workshops", setup="{N} students are placed in {k} workshops", groups=["pottery workshop", "weaving workshop", "carving workshop"],
         at="is in the {g}", out="is not in the {g}", be="be in the {g}", same="are in the same workshop", apart="are in different workshops",
         kind=("student", "students"), **WHO),
    dict(id="greenhouse benches", setup="{N} herbs are placed on {k} benches in a greenhouse", groups=["sunny bench", "shaded bench", "heated bench"],
         at="is on the {g}", out="is not on the {g}", be="be on the {g}", same="are on the same bench", apart="are on different benches",
         **things("herb", "herbs", PLANTS)),
    dict(id="trip minibuses", setup="{N} hikers are divided among {k} minibuses", groups=["white minibus", "yellow minibus", "silver minibus"],
         at="is in the {g}", out="is not in the {g}", be="be in the {g}", same="are in the same minibus", apart="are in different minibuses",
         kind=("hiker", "hikers"), **WHO),
    dict(id="harbour piers", setup="{N} boats are moored at {k} piers", groups=["east pier", "west pier", "long pier"],
         at="is at the {g}", out="is not at the {g}", be="be at the {g}", same="are at the same pier", apart="are at different piers",
         **things("boat", "boats", SHIPS)),
    dict(id="laboratories", setup="{N} projects are assigned to {k} laboratories",
         groups=["coastal laboratory", "city laboratory", "mountain laboratory"],
         at="is at the {g}", out="is not at the {g}", be="be at the {g}", same="are at the same laboratory", apart="are at different laboratories",
         **things("project", "projects", PROJECTS)),
    dict(id="mobile clinics", setup="{N} villages are divided among {k} mobile clinics",
         groups=["northern clinic", "central clinic", "southern clinic"],
         at="is served by the {g}", out="is not served by the {g}", be="be served by the {g}", same="are served by the same clinic",
         apart="are served by different clinics", **things("village", "villages", PLACES)),
]


def feature(noun: str, nouns: str, is_: str, not_: str, be: str, values: str) -> dict:
    """One thing that differs from person to person, such as the drink each one orders."""
    return {"noun": noun, "nouns": nouns, "is": is_, "not": not_, "be": be, "values": values.split(", ")}


MATCH = [
    dict(id="cafe orders", setup="{N} colleagues meet at a cafe", parts=[
        feature("drink", "drinks", "orders {v}", "does not order {v}", "order {v}", "tea, coffee, cocoa, juice, water"),
        feature("way of travelling", "ways of travelling", "travels by {v}", "does not travel by {v}", "travel by {v}",
                "bus, tram, train, car, ferry")]),
    dict(id="music school", setup="{N} students go to the same evening school", parts=[
        feature("instrument", "instruments", "plays the {v}", "does not play the {v}", "play the {v}", "cello, flute, guitar, piano, trumpet"),
        feature("language", "languages", "studies {v}", "does not study {v}", "study {v}", "Greek, Hindi, Korean, Spanish, Swahili")]),
    dict(id="allotments", setup="{N} gardeners have neighbouring allotments", parts=[
        feature("vegetable", "vegetables", "grows {v}", "does not grow {v}", "grow {v}", "beans, carrots, leeks, onions, spinach"),
        feature("pet", "pets", "keeps a {v}", "does not keep a {v}", "keep a {v}", "cat, dog, parrot, rabbit, tortoise")]),
    dict(id="neighbours", setup="{N} neighbours live in the same street", parts=[
        feature("door colour", "door colours", "has a {v} door", "does not have a {v} door", "have a {v} door", "blue, green, red, white, yellow"),
        feature("hobby", "hobbies", "enjoys {v}", "does not enjoy {v}", "enjoy {v}", "chess, fishing, knitting, painting, sailing")]),
    dict(id="bake sale", setup="{N} bakers take part in a cake sale", parts=[
        feature("cake", "cakes", "bakes the {v} cake", "does not bake the {v} cake", "bake the {v} cake", "almond, carrot, cherry, lemon, walnut"),
        feature("apron colour", "apron colours", "wears a {v} apron", "does not wear a {v} apron", "wear a {v} apron",
                "black, brown, grey, pink, purple")]),
    dict(id="field station", setup="{N} scientists share a field station", parts=[
        feature("subject", "subjects", "studies {v}", "does not study {v}", "study {v}", "beetles, frogs, lichens, owls, seals"),
        feature("task", "tasks", "looks after the {v}", "does not look after the {v}", "look after the {v}",
                "boat, generator, kitchen, radio, telescope")]),
    dict(id="fitness club", setup="{N} friends belong to the same sports club", parts=[
        feature("sport", "sports", "practises {v}", "does not practise {v}", "practise {v}", "boxing, cycling, fencing, rowing, tennis"),
        feature("bag colour", "bag colours", "carries a {v} bag", "does not carry a {v} bag", "carry a {v} bag", "blue, green, red, white, yellow")]),
    dict(id="theatre group", setup="{N} volunteers help a theatre group", parts=[
        feature("job", "jobs", "takes care of the {v}", "does not take care of the {v}", "take care of the {v}",
                "costumes, lighting, music, scenery, tickets"),
        feature("snack", "snacks", "brings {v}", "does not bring {v}", "bring {v}", "crisps, fruit, nuts, olives, popcorn")]),
]

DAYS = "Monday Tuesday Wednesday Thursday Friday".split()
_BY_DAY = dict(slots=DAYS, at="on {s}", or_="on {s} or {t}", low="on an earlier day than", same="on the same day as", prev="exactly one day before",
               each="each day", slot="day")
_BY_WEEK = dict(slots=["week 1", "week 2", "week 3", "week 4"], at="in {s}", or_="in {s} or {t}", low="in an earlier week than",
                same="in the same week as",
                prev="exactly one week before", each="each week", slot="week")
_BY_FLOOR = dict(slots=["floor 1", "floor 2", "floor 3", "floor 4"], at="on {s}", or_="on {s} or {t}", low="on a lower floor than",
                 same="on the same floor as",
                 prev="exactly one floor below", each="on each floor", slot="floor")

SCHEDULE = [
    dict(id="mobile library", setup="{N} villages are visited by a mobile library", verb=done("visited"), **_BY_DAY,
         **things("village", "villages", PLACES)),
    dict(id="class presentations", setup="{N} students present their work to the class", verb=act("present", "presents"), **_BY_DAY, **WHO),
    dict(id="project launches", setup="{N} projects are launched by a software team", verb=done("launched"), **_BY_WEEK,
         **things("project", "projects", PROJECTS)),
    dict(id="block of flats", setup="{N} tenants live in a block of flats, where floor 1 is the lowest", verb=act("live", "lives"), **_BY_FLOOR,
         **WHO),
    dict(id="boat servicing", setup="{N} boats are serviced at a boatyard", verb=done("serviced"), **_BY_DAY, **things("boat", "boats", SHIPS)),
    dict(id="film club", setup="{N} films are shown by a film club", verb=done("shown"), **_BY_WEEK, **things("film", "films", TITLES)),
    dict(id="staff training", setup="{N} employees attend a first-aid course, one session each", verb=act("attend", "attends"), **_BY_DAY, **WHO),
    dict(id="office building", setup="{N} architects work in an office building, where floor 1 is the lowest", verb=act("work", "works"),
         **_BY_FLOOR, **WHO),
    dict(id="canteen menu", setup="{N} dishes are served by a canteen, each of them once", verb=done("served"), **_BY_DAY,
         **things("dish", "dishes", DISHES)),
    dict(id="house guests", setup="{N} guests arrive at a mountain lodge", verb=act("arrive", "arrives"), **_BY_WEEK, **WHO),
]


def trait(is_: str, be: str, same: str, apart: str, noun: str, first: str, second: str) -> dict:
    return {"is": is_, "be": be, "same": same, "apart": apart, "noun": noun, "values": (first, second)}


_CLUB = trait("is from the {v} club", "be from the {v} club", "are from the same club", "are from different clubs", "clubs", "Lake", "River")
_VAN = trait("is painted {v}", "be painted {v}", "are the same colour", "are different colours", "colours", "blue", "white")
ORDER_TRAIT = [
    dict(id="rowing race", setup="{N} rowers finish a time trial, one after another, with no ties", verb=act("finish", "finishes"), trait=_CLUB,
         kind=("rower", "rowers"), **WHO),
    dict(id="boat parade", setup="{N} boats sail past a lighthouse, one after another", verb=act("pass", "passes"), trait=_VAN,
         **things("boat", "boats", SHIPS)),
    dict(id="science fair", setup="{N} students show their projects at a science fair, one after another", verb=act("present", "presents"),
         trait=trait("is from the {v} school", "be from the {v} school", "are from the same school", "are from different schools", "schools", "Hill",
                     "Valley"), kind=("student", "students"), **WHO),
    dict(id="gallery talks", setup="{N} guides give short talks in a museum, one after another", verb=act("speak", "speaks"),
         trait=trait("speaks in {v}", "speak in {v}", "speak in the same language", "speak in different languages", "languages", "French", "Arabic"),
         kind=("guide", "guides"), **WHO),
    dict(id="village concert", setup="{N} pieces are played at a village concert, one after another", verb=done("played"),
         trait=trait("is a {v}", "be a {v}", "are the same kind of piece", "are different kinds of piece", "kinds of piece", "waltz", "march"),
         **things("piece", "pieces", TITLES)),
    dict(id="parcel round", setup="A courier delivers one parcel to each of {n} villages, one after another", verb=done("visited"),
         trait=trait("gets a {v} parcel", "get a {v} parcel", "get parcels of the same size", "get parcels of different sizes", "parcel sizes",
                     "large", "small"),
         **things("village", "villages", PLACES)),
    dict(id="tasting", setup="{N} dishes are tasted in a cooking contest, one after another", verb=done("tasted"),
         trait=trait("is a {v} dish", "be a {v} dish", "are the same kind of dish", "are different kinds of dish", "kinds of dish", "mild", "spicy"),
         **things("dish", "dishes", DISHES)),
    dict(id="bay swim", setup="{N} swimmers set off across a bay, one after another", verb=act("start", "starts"),
         trait=trait("wears a {v} cap", "wear a {v} cap", "wear caps of the same colour", "wear caps of different colours", "cap colours", "red",
                     "yellow"), kind=("swimmer", "swimmers"), **WHO),
]
