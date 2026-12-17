# Travel Order Resolver

Type a travel request in French, get a train route.

```
"jvoudrai aler a lil depui marseill"
        ↓
Marseille Saint-Charles > Avignon TGV > Marne-la-Vallée Chessy > Aéroport Charles de Gaulle 2 TGV > Lille Flandres
```

The sentence can be in any order, with typos, or not be a travel request at all. I built this as an individual project during my MSc at Epitech (August 2026).

## How it works

```mermaid
flowchart LR
    A[French sentence] --> B[Find departure and arrival<br/>DistilBERT or dictionary]
    B --> C[Match real stations<br/>lill = Lille Flandres]
    C --> D[Fastest route<br/>Dijkstra in Neo4j]
```

I wrote two ways of reading the sentence, to see if training a model was worth it:

- **Dictionary**: a list of French stations and a few rules on the word before each one. No training.
- **DistilBERT**: a language model fine-tuned on sentences I generated, because no dataset existed.

## Results

![Trips found by each method](docs/images/results.png)

On clean sentences the dictionary does fairly well. With typos it drops to 40.7%, while the model stays at 98.4%.

Two things to keep in mind:

- The test sentences are generated the same way as the training ones. Real users would give a lower score.
- I made small changes to the dataset after these measures. The dictionary now scores 66.3% instead of 65.6%.

The [full report](docs/REPORT.pdf) explains the choices behind each step.

## Try it

You need Python 3.12.

```bash
pip install -r requirements.txt
```

Write one request per line in `sentences.txt`, as `id,sentence`:

```
1,je veux aller de Lyon a Paris
2,bonjour ca va
3,un billet pour Marseille depuis Lille, svp
```

The dictionary method works right away:

```bash
python extract.py sentences.txt --method dictionary
```

```
1,Lyon,Paris
2,INVALID
3,Lille,Marseille
```

### Train the model

The trained model is too big for GitHub, so you have to train it. It takes about 3 hours on a CPU.

```bash
python -m dataset.generate
python -m dataset.convert_to_bio
python -m ner_model.training.train
```

Then run `python extract.py sentences.txt`, or compare both methods with `python evaluate.py`.

### Get the routes

You need a Neo4j database with the APOC plugin. Copy `.env.example` to `.env`, add your password, then load the stations. This empties the database first.

```bash
python -m graph.import_neo4j
python extract.py sentences.txt --method dictionary -o trips.txt
python find_route.py trips.txt --details
```

## Project structure

```
extract.py        sentences to departure and arrival
find_route.py     departure and arrival to train route
evaluate.py       compares the two methods
dataset/          generates and labels the 50,000 sentences
dictionary/       first method, without training
ner_model/        second method, DistilBERT
graph/            railway graph, station matching and Dijkstra
docs/             report and figures
```

## Limits

- The route adds up travel times between stations. It ignores waiting and train changes.
- Ten of the 501 templates taken from an older project have the departure and arrival swapped. That is 0.3% of all templates, to fix before the next training.
- It only reads text, there is no speech recognition.

## Credits

Station lists and timetables come from the SNCF open data. 501 of the 3,237 sentence templates come from an earlier group project.
