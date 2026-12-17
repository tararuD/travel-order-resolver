# Travel Order Resolver: project report

Talal Bounaama, individual project, August 2026

1. [The problem](#1-the-problem)
2. [The dataset](#2-the-dataset)
3. [The dictionary](#3-the-dictionary)
4. [DistilBERT](#4-distilbert)
5. [Comparison](#5-comparison)
6. [Finding the route](#6-finding-the-route)

## 1. The problem

A user should be able to type a normal sentence in French and get a train route. There is no form with a departure field and an arrival field, just a sentence like they would write to a friend.

Three things make it hard:

- **The sentence is free.** "de Lyon à Paris", "un billet Lyon Paris" and "rejoindre Paris en partant de Lyon" all ask for the same trip. The first city is not always the departure.
- **People make mistakes.** In "jveu alle de pau a toulous" there are no accents, no capital letters, and several typos.
- **Some sentences are not requests.** For "il y a une grève demain" or "bonjour ça va", the right answer is "invalid", not an invented trip.

I only worked on written text. Speech recognition is out of scope.

I wrote two methods to find the departure and the arrival. The first is a dictionary of stations with simple rules, which learns nothing and gives a score to beat. The second is DistilBERT, trained on 40,000 sentences. Once both stations are known, Dijkstra finds the route in a graph stored in Neo4j.

## 2. The dataset

No dataset existed for this problem, so I had to build one. It was the longest part of the project, and the one that changed the results the most.

### Places

The names come from two SNCF open data files, `gares-de-voyageurs.csv` and `liste-des-gares.csv`, plus a list of cities. Together they give 4,446 names.

The second file has 6,469 stopping points, but 3,190 of them are freight or technical sites. I only kept the ones open to passengers. Otherwise the model would learn destinations where nobody can get off.

### Templates

A template is a sentence with two blanks: "je veux aller a {arrival} depuis {departure}".

| Source | Templates |
|---|---|
| Taken from an earlier group project | 501 |
| Written by hand to fill gaps | 52 |
| Built by combining phrases | 2,684 |
| **Total** | **3,237** |

The combined ones mix 23 ways to start a sentence, 6 ways to announce the arrival, 7 ways to announce the departure, and both orders. Sentences without a verb ("un billet pour...") and very short ones ("trajet Lyon Paris") come on top.

With only hand-written templates, the model learned whole sentences instead of the language. It knew "rejoindre X au départ de Y" but failed on "rejoindre X en partant de Y". Mixing everything fixed that.

### Noise and invalid sentences

45% of the sentences are damaged on purpose. The changes are picked at random: lowercase, no accents, no hyphens, no final punctuation, typos in station names, typos in the other words.

35% of the sentences are not travel requests. They mention a single city, talk about trains without asking for a trip, are off topic, or make no sense. Without them, the model would find a trip everywhere.

### Labels

The model uses the BIO format. B marks the beginning of a station, I its next words, and O everything else.

| je | veux | aller | a | Paris | depuis | Toulouse |
|---|---|---|---|---|---|---|
| O | O | O | O | B-DEST | O | B-DEP |

B and I let a name with several words count as one station:

| Saint | - | Fons |
|---|---|---|
| B-DEST | I-DEST | I-DEST |

### Split

The 50,000 sentences are shuffled, then split into 40,000 for training, 5,000 for validation and 5,000 for testing.

## 3. The dictionary

This method applies rules written by hand. It splits the sentence into words, looks for known stations, then reads the word just before each one to decide if it is the departure or the arrival.

### Splitting the words

I only use spaCy for its French tokenizer. No language model is loaded. It handles punctuation and apostrophes better than cutting on spaces:

| Text | spaCy | Cutting on spaces |
|---|---|---|
| Lyon. | `Lyon` `.` | `Lyon.` (wrong) |
| aujourd'hui | `aujourd'hui` | `aujourd'hui` |
| j'aimerais | `j'` `aimerais` | `j'aimerais` (wrong) |

"aujourd'hui" and "j'aimerais" both have an apostrophe, but only the second one should be cut.

### Finding the stations

The 4,446 names are stored in lowercase, without accents, hyphens or apostrophes. The words of the sentence go through the same cleaning, so "AIX EN PROVENCE" matches "Aix-en-Provence".

### Clue words

In "je pars de Lyon pour Paris", "de" announces a departure and "pour" an arrival. The code has seven words for each.

"un billet Toulouse Paris" has no clue word at all. In that case the first city becomes the departure, which is a guess and not a rule.

### Where it fails

"marseille" is in the dictionary, "marseill" is not. The method has no idea the two are close, so the station disappears and the request is marked as invalid. It also only knows the clue words I listed, and only looks at one word before each station.

## 4. DistilBERT

### Why this model

DistilBERT reads the whole sentence, including what comes after a word. It is a lighter version of BERT, with 6 layers instead of 12 and about 40% fewer parameters.

I used `distilbert-base-multilingual-cased`, trained on 104 languages including French. It already knows that "Lyon" is a place. It does not know what a departure or an arrival is, and that is what my training adds. In practice, I put a last layer on top with five outputs, one per BIO label.

### Attention

The model looks at all the words at once. For each word, it compares it with all the others and mixes in what they bring. After that, "Paris" is no longer just a city, it is "Paris, with an *à* before it, in a sentence that also says *pars de*". This happens six times, once per layer, and the last layer picks the label.

### Subwords

The model does not cut a sentence into words but into pieces of words, because most station names are not in its vocabulary. `##` means the piece continues the previous one.

```
toulouse   tou   ##lou  ##se
marseille  mars  ##eille
marseill   mars  ##eil  ##l
```

This is why it handles typos. "marseille" and "marseill" start with the same piece, so the misspelled word stays close to the right one.

### One label, several pieces

I have one label per word, but the model sees several pieces. Only the first piece keeps the label, and the others get -100, which means "do not count this one".

| [CLS] | tou | ##lou | ##se | [SEP] |
|---|---|---|---|---|
| -100 | B-DEST | -100 | -100 | -100 |

Using O for the other pieces would teach the model that "##lou" is not part of a station. Repeating B-DEST would teach it that "##lou" alone announces a destination. Both are wrong.

This choice matters again when reading the answers. At first I used a setting that also listened to the other pieces, and I got "ann" instead of "annecy". The model had never learned anything on those pieces. Trusting only the first one fixed it, without training again.

### Training settings

| Setting | Value | Why |
|---|---|---|
| Epochs | 3 | the model is already trained, so the score stops improving quickly |
| Batch size | 16 | sentences seen before each update |
| Learning rate | 5e-5 | a common value for fine-tuning |
| Max length | 64 pieces | travel requests are short |
| Weight decay | 0.01 | limits overfitting |

### A smaller model

I also tried removing layers. With 2 layers instead of 6, the model answers 2.1 times faster and loses 1.9 points of F1.

## 5. Comparison

Both methods are tested on the same 5,000 sentences, never used for training.

| | Dictionary | DistilBERT |
|---|---|---|
| Valid or invalid | 85.4% | 99.9% |
| Departure | 65.9% | 99.3% |
| Arrival | 65.8% | 99.2% |
| **Departure and arrival** | **65.6%** | **98.9%** |

The last line is the one that counts, since a trip needs both stations.

The dictionary rejects every sentence where it does not recognise two stations, so it loses the real requests with typos.

![Trips found by each method](images/results.png)

The gap depends on how the sentence is written. On clean sentences it is 13 points, which is an honest result for a method that learns nothing. On noisy sentences it reaches almost 58 points.

These scores have a limit: the test sentences come from the same templates as the training ones. They show that the model handles typos and word order, not that it would reach 98.9% with real users.

## 6. Finding the route

The model returns two pieces of text. Turning them into a route takes a graph, a way to match the text with real stations, and a shortest path algorithm.

### The graph

Neo4j stores nodes and the relations between them. Here a node is a station, and a relation is a direct link with its travel time.

The data comes from the GTFS files where SNCF publishes its timetables. I removed the buses and the stations outside France, and kept the fastest train for each link. The result is 2,419 stations and 3,870 links.

![Route from Marseille to Lille](images/route.png)

### Matching the station

The model does not fix the spelling. For "jvoudrai aler a lil depui marseill", it returns "marseill" and "lil". The right station is found in five tries, from strict to tolerant, stopping at the first one that works:

1. the full name, "lille flandres"
2. the city, "lille"
3. the start of a full name, "paris gare de lyon"
4. a full name that looks similar, "lille flandre"
5. a city that looks similar, "lill"

Several stations can share a name. "marseille" matches four, so I keep the one with the most trains:

| Station | Trains |
|---|---|
| Marseille Saint-Charles | 2,515 |
| Marseille Blancarde | 536 |
| Marseille-en-Beauvaisis | 118 |
| Marseille Arenc Euroméditerranée | 74 |

### Dijkstra

Dijkstra starts from the departure and always moves to the closest station not visited yet, adding up the travel times. It needs positive weights, which is always true for durations. I call the version that runs inside Neo4j, so the graph never has to leave the database.

With V stations and E relations, the worst case is O((V + E) log V), around 114,000 operations here. It is usually much less, because the search stops at the destination. From Toulouse to Pau it visits 183 stations out of 2,419:

![Stations visited between Toulouse and Pau](images/dijkstra.png)

The route takes 122 minutes and goes through Toulouse Matabiau, Saint-Agne, Muret, Boussens, Saint-Gaudens, Tarbes, Lourdes and Pau.

The total only counts the time spent on trains. Waiting and changing trains are not included.
