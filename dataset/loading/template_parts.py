"""French phrases combined to build the templates."""

STARTS_WITH_PREPOSITION: list[str] = [
    "je veux aller", "je voudrais aller", "j'aimerais aller", "je souhaite aller",
    "je dois aller", "comment aller", "je compte aller", "je vais",
    "je veux me rendre", "je voudrais me rendre", "je souhaite me rendre",
    "je dois me rendre", "comment me rendre", "j'aimerais me rendre",
    "je veux voyager", "je souhaite voyager", "je voudrais voyager",
    "je veux partir", "je voudrais partir", "je pense partir",
    "il faut que j'aille", "je cherche a aller", "on voudrait aller",
]

# "rejoindre Paris", with nothing between the verb and the city
STARTS_WITHOUT_PREPOSITION: list[str] = [
    "je veux rejoindre", "je voudrais rejoindre", "je souhaite rejoindre",
    "je dois rejoindre", "comment rejoindre", "j'aimerais rejoindre",
]

STARTS_WITHOUT_VERB: list[str] = [
    "un billet", "un aller simple", "un aller-retour", "un trajet",
    "des horaires", "quels trains", "le prochain train", "un train",
    "l'itineraire", "le meilleur trajet", "une reservation", "quel train",
    "je cherche un train", "je voudrais un billet", "donne-moi les horaires",
]

ARRIVAL_CLUES: list[str] = [
    "a", "vers", "pour", "jusqu'a", "en direction de", "a destination de",
]
ARRIVAL_CLUES_AFTER_NOUN: list[str] = ["pour", "vers", "a destination de"]

DEPARTURE_CLUES: list[str] = [
    "de", "depuis", "en partant de", "au depart de",
    "en partance de", "en venant de", "a partir de",
]

# No clue word here, only the order tells the departure from the arrival
BARE_FORMS: list[str] = [
    "", "trajet", "billet", "horaires", "itineraire", "je cherche",
    "train", "un billet", "un trajet", "un aller", "un aller simple",
    "un aller-retour", "le train", "les horaires", "l'itineraire",
    "un train", "des billets", "reservation", "une reservation",
]

# Repeated entries are more likely to be picked
ENDINGS: list[str] = [
    "", "", "", " s'il vous plait", " svp", " demain", " ce soir",
    " demain matin", " la semaine prochaine", " pour deux personnes",
    " en premiere classe", " le plus tot possible", " cet apres-midi",
]

PUNCTUATION: list[str] = ["", "", ".", ".", " ?"]
