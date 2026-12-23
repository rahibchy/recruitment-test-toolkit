"""Groups and figures for the inference questions."""
from ._critical_logic import Group as G

# Five properties each. None of them implies or excludes another in ordinary life.
GROUPS = [
    G("parcels", "A parcel depot in Norvale has fixed rules for the parcels that it handles.", "parcel", "parcels", "that",
      ("be insured", "carry a red label", "be weighed twice", "travel by night", "need a signature")),
    G("courses", "A college describes its evening courses in the following way.", "course", "courses", "that",
      ("include a field trip", "end with an exam", "be taught in English", "require a laptop", "last for ten weeks")),
    G("volunteers", "A town museum has these arrangements for its volunteers.", "volunteer", "volunteers", "who",
      ("lead guided tours", "have a key to the archive", "wear a blue badge", "work on Sundays", "speak at school visits")),
    G("bus_routes", "The following is known about the bus routes in the city of Tamsel.", "route", "routes", "that",
      ("stop at the hospital", "run after midnight", "have a ticket inspector", "use electric buses", "cross the river")),
    G("samples", "A laboratory follows strict rules for the water samples that it receives.", "sample", "samples", "that",
      ("contain copper", "be tested twice", "be kept in the dark", "come from the harbour", "have a yellow seal")),
    G("flats", "An agent gives this description of the flats in a new building.", "flat", "flats", "that",
      ("have a balcony", "face the courtyard", "come with a parking space", "include a storage room", "have two bathrooms")),
    G("trainees", "A shipyard has the following rules for its trainees.", "trainee", "trainees", "who",
      ("operate the crane", "attend the Monday briefing", "have a personal locker", "work in the paint shop", "carry a radio")),
    G("library_books", "The following is true of the books in the library of a small college.", "book", "books", "that",
      ("be on a reading list", "be kept in the basement", "have a digital copy", "carry a green sticker", "need repair")),
    G("machines", "A furniture workshop has these rules for its machines.", "machine", "machines", "that",
      ("run on batteries", "be checked every week", "have a safety guard", "stand near the window", "need a permit")),
    G("club_members", "A sports club has published these facts about its members.", "member", "members", "who",
      ("train before breakfast", "use the swimming pool", "pay the full fee", "coach a junior team", "live outside the town")),
    G("garden_plants", "The gardener of a public park keeps these notes about the plants there.", "plant", "plants", "that",
      ("flower in winter", "grow in the greenhouse", "be watered every day", "have a name plate", "come from a seed bank")),
    G("recipes", "A publisher has these rules for the recipes in a new cookbook.", "recipe", "recipes", "that",
      ("contain nuts", "take more than an hour", "come with a photograph", "use fresh herbs", "appear in the first chapter")),
    G("market_stalls", "The office that runs a street market has these rules for its stalls.", "stall", "stalls", "that",
      ("sell hot food", "have a fire blanket", "stand beside the fountain", "open before eight", "accept cards")),
    G("software_tickets", "A help desk deals with the requests that it receives as follows.", "request", "requests", "that",
      ("come from a manager", "be marked urgent", "receive an answer the same day", "arrive by telephone", "concern a printer")),
]

# Three outcomes, of which each member has exactly one, and then two conditions.
OUTCOMES = [
    G("travel_claims", "A company deals with the travel claims of its staff in three ways. Each claim is either paid in full, paid in part or "
      "refused, and no claim is dealt with in more than one of these ways.", "claim", "claims", "that",
      ("be paid in full", "be paid in part", "be refused", "arrive late", "lack a receipt")),
    G("freight", "A freight company sends each crate by exactly one of three means: by road, by rail or by air.", "crate", "crates", "that",
      ("go by road", "go by rail", "go by air", "weigh more than a tonne", "contain batteries")),
    G("essays", "A student magazine makes one of three decisions about each essay that it receives. The essay is printed, returned to its author or "
      "passed on to another magazine.", "essay", "essays", "that",
      ("be printed", "be returned to its author", "be passed on to another magazine", "exceed 3,000 words", "lack a list of sources")),
    G("nursery_plants", "A plant nursery decides in autumn what to do with each of its young plants. Each one is moved to the "
      "greenhouse, planted in the field or sold, and exactly one of these things is done with it.", "plant", "plants", "that",
      ("be moved to the greenhouse", "be planted in the field", "be sold", "have pale leaves", "be less than a year old")),
    G("visitor_badges", "Every visitor to a research centre is given exactly one badge, which is red, blue or white.", "visitor", "visitors", "who",
      ("get a red badge", "get a blue badge", "get a white badge", "arrive before nine", "bring a camera")),
    G("old_bicycles", "A workshop accepts old bicycles as gifts. Each bicycle is either repaired, given to a school or taken "
      "apart, and it never has more than one of these fates.", "bicycle", "bicycles", "that",
      ("be repaired", "be given to a school", "be taken apart", "have a bent frame", "lack a front wheel")),
    G("rock_samples", "A geologist puts each rock that is brought back from a trip into one of three boxes, marked north, south "
      "and east. No rock is left over.",
      "rock", "rocks", "that",
      ("go into the north box", "go into the south box", "go into the east box", "contain iron", "have a smooth surface")),
    G("festival_stalls", "The organisers of a food festival give every stall a place. The place is in the hall, in the courtyard "
      "or on the bridge, and each stall has only one.", "stall", "stalls", "that",
      ("stand in the hall", "stand in the courtyard", "stand on the bridge", "use a gas cooker", "need running water")),
]

# who, did (past), all of them, the part that is counted, the rest
COUNTS = [
    ("meals", "the canteen of a printing firm", "served", "meals", "vegetarian meals", "meals with meat or fish"),
    ("bicycles", "a bicycle shop", "sold", "bicycles", "electric bicycles", "bicycles without a motor"),
    ("tickets", "a small museum", "sold", "tickets", "reduced tickets", "full-price tickets"),
    ("letters", "a village post office", "handled", "letters", "registered letters", "ordinary letters"),
    ("students", "a language school", "enrolled", "students", "beginners", "students with some experience"),
    ("bookings", "a mountain hotel", "took", "bookings", "bookings from abroad", "bookings from within the country"),
    ("loans", "a town library", "lent out", "books", "children's books", "books for adults"),
    ("chairs", "a furniture maker", "produced", "chairs", "folding chairs", "chairs that do not fold"),
    ("loaves", "a bakery", "baked", "loaves", "brown loaves", "white loaves"),
    ("patients", "a dental clinic", "treated", "patients", "patients under 18", "patients aged 18 or over"),
]
PERIODS = [("in March", "in April"), ("in the first week", "in the second week"), ("last year", "this year"), ("in 2021", "in 2022"),
           ("last summer", "this summer")]

# the whole, its two parts, its members, what some of them do
TWO_PARTS = [
    ("two_offices", "A design company has two offices, one in Lund Street and one in Park Street", "the Lund Street office", "the Park Street office",
     "staff", "cycle to work"),
    ("two_schools", "The only two schools in the village of Tarn are Hill School and Lake School", "Hill School", "Lake School",
     "pupils", "play an instrument"),
    ("two_shifts", "A bottling plant has an early shift and a late shift, and all of its workers belong to one of them",
     "the early shift", "the late shift", "workers", "live in the town"),
    ("two_blocks", "A housing estate consists of an east block and a west block", "the east block", "the west block", "tenants", "own a car"),
    ("two_courses", "At a cookery school, every student takes either the short course or the long course", "the short course", "the long course",
     "students", "pay in advance"),
    ("two_villages", "The island of Skal has two villages, Norby and Sorby, and nobody lives outside them",
     "Norby", "Sorby", "residents", "work in fishing"),
    ("two_teams", "A sales department is made up of a home team and an export team",
     "the home team", "the export team", "employees", "speak Spanish"),
    ("two_ships", "A research institute owns two ships, the Petrel and the Tern, and each of its sailors serves on one of them",
     "the Petrel", "the Tern", "sailors", "hold a diving certificate"),
]

# the group, its members, first thing, second thing (both as plural verb phrases)
OVERLAPS = [
    ("club_overlap", "a sports club", "members", "play tennis", "swim every week"),
    ("firm_overlap", "an engineering firm", "employees", "speak French", "have a driving licence"),
    ("school_overlap", "a music school", "students", "play the piano", "sing in the choir"),
    ("cafe_overlap", "a chain of cafés", "branches", "sell sandwiches", "open before seven"),
    ("village_overlap", "a mountain village", "households", "own a car", "heat with wood"),
    ("library_overlap", "a library", "readers", "borrow novels", "read newspapers there"),
    ("farm_overlap", "a farming association", "farms", "keep animals", "grow vegetables"),
    ("travel_overlap", "a travel club", "members", "collect old maps", "study a foreign language"),
]
