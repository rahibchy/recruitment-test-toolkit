"""Names and settings for word problems.

Everything here is made up and neutral: no real companies, no country-specific places.
"""

TOWNS = ("Riverton", "Lakeside", "Hillview", "Eastport", "Westbrook",
         "Millbrook", "Greenvale", "Stonebridge", "Oakhurst", "Fairhaven")

# Businesses that pay rent or take money every day
SHOPS = ("a bakery", "a bookshop", "a small café", "a flower shop", "a bicycle repair shop",
         "a hair salon", "a pharmacy", "a toy shop")

# (shop, what it sells), for goods that cost a few hundred
SELLERS = (("an electronics shop", "laptop"), ("a furniture store", "sofa"),
           ("a mobile phone shop", "smartphone"), ("a home appliance store", "washing machine"),
           ("a bicycle shop", "bicycle"), ("a camera shop", "camera"),
           ("a furniture store", "dining table"), ("an electronics shop", "television"))

# (maker, plural, singular), for goods that cost a few tens
MAKERS = (("a print shop", "posters", "poster"), ("a clothing workshop", "T-shirts", "T-shirt"),
          ("a pottery studio", "mugs", "mug"), ("a toy maker", "puzzles", "puzzle"),
          ("a candle maker", "candles", "candle"), ("a leather workshop", "wallets", "wallet"))

# Two machines or teams, and what they turn out
WORKERS = (("Machine A", "Machine B"), ("Team A", "Team B"), ("Line A", "Line B"))
OUTPUTS = ("labels", "cartons", "envelopes", "bottles", "notebooks", "gift boxes")

STAFF_GROUPS = (("engineers", "designers"), ("analysts", "accountants"),
                ("teachers", "administrators"), ("nurses", "technicians"))

DIVISIONS = (("Alpha", "Beta", "Gamma"), ("North", "Central", "South"),
             ("Retail", "Online", "Corporate"), ("Food", "Clothing", "Homeware"))
MONTHS = (("January", "February", "March"), ("April", "May", "June"),
          ("July", "August", "September"), ("October", "November", "December"))

# (items, word for a bad one)
BATCHES = (("phones", "faulty"), ("chargers", "defective"),
           ("light bulbs", "faulty"), ("keyboards", "defective"))

VEHICLES = ("a delivery van", "a bus", "a truck", "a car")

SURVEYS = (("use its mobile app", "use its website"),
           ("shop in its physical stores", "shop online"),
           ("pay by card", "pay by bank transfer"),
           ("read its weekly newsletter", "follow its social media page"))
STAFF_ACTIVITIES = (("attended the morning training", "attended the evening training"),
                    ("used the office gym", "used the office canteen"),
                    ("took the online safety course", "took the first-aid course"),
                    ("joined the football team", "joined the book club"))

# What a table counts, and the four rows it is split into
COUNTED = (("visitors", ("Castle", "Aquarium", "Gallery", "Gardens")),
           ("passengers", ("Red line", "Blue line", "Green line", "Yellow line")),
           ("books lent", ("Fiction", "Science", "History", "Travel")),
           ("repairs", ("Heating", "Plumbing", "Electrical", "Roofing")),
           ("patients", ("Clinic A", "Clinic B", "Clinic C", "Clinic D")),
           ("rooms booked", ("Single rooms", "Double rooms", "Family rooms", "Suites")))
BRANCHES = (("Harbour", "Station", "Market"), ("North", "Central", "South"), ("Riverside", "Hilltop", "Old Town"),
            ("Airport", "High Street", "Campus"))

# (what the money is for, its four headings)
BUDGETS = (("a staff training day", ("Venue", "Speakers", "Food", "Travel")),
           ("a village festival", ("Stage", "Music", "Safety", "Publicity")),
           ("a school science week", ("Equipment", "Visits", "Printing", "Prizes")),
           ("an office move", ("Transport", "Furniture", "Cabling", "Cleaning")),
           ("a garden project", ("Plants", "Tools", "Paving", "Labour")),
           ("a short film", ("Cast", "Crew", "Costumes", "Editing")))

SURVEYS_OF_THREE = (("bank customers", "use online banking", "use the mobile app", "use standing orders"),
                    ("hotel guests", "eat breakfast there", "use the pool", "book a tour"),
                    ("library members", "borrow books", "read the newspapers", "go to talks"),
                    ("commuters", "take the train", "take the bus", "cycle"))
