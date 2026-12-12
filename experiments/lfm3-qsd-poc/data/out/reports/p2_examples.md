# P2 examples (5 per category)

Each pair: the original question, the changed question, and the QSD-checked answers.


## Rule reasoning: answer must change (FLIP)

**train-horn-flip-0000** — change: `{'edit': 'negate_rule_conclusion', 'target': "Rule(premises=(Atom(predicate='shy', args=('?x',), negated=True),), conclusion=Atom(predicate='dusty', args=('?x',), negated=True))"}`

- Original (True):

```
Dino is glad. If someone is fancy and they are heavy then they are not shy. If someone is not shy then they are not dusty. If someone is proud then they are not merry. Cleo is tidy. Dino is heavy. Dino is fancy. If someone is tidy then they are dusty. If someone is heavy then they are proud. Dino is clever.
Statement: Dino is not dusty.
Based only on the facts and rules above, is the statement True, False, or Unknown? Answer with one word.
```
- Changed (False):

```
Dino is glad. If someone is fancy and they are heavy then they are not shy. If someone is not shy then they are dusty. If someone is proud then they are not merry. Cleo is tidy. Dino is heavy. Dino is fancy. If someone is tidy then they are dusty. If someone is heavy then they are proud. Dino is clever.
Statement: Dino is not dusty.
Based only on the facts and rules above, is the statement True, False, or Unknown? Answer with one word.
```

**train-horn-flip-0001** — change: `{'edit': 'negate_rule_conclusion', 'target': "Rule(premises=(Atom(predicate='lazy', args=('?x',), negated=False),), conclusion=Atom(predicate='bright', args=('?x',), negated=False))"}`

- Original (False):

```
Ada is noisy. Eli is shy. If someone is lazy then they are bright. If someone is bright and they are lazy then they are dusty. If someone is not fancy then they are lazy. If someone is noisy then they are not fancy. Eli is not lazy. Ada is dusty.
Statement: Ada is not bright.
Based only on the facts and rules above, is the statement True, False, or Unknown? Answer with one word.
```
- Changed (True):

```
Ada is noisy. Eli is shy. If someone is lazy then they are not bright. If someone is bright and they are lazy then they are dusty. If someone is not fancy then they are lazy. If someone is noisy then they are not fancy. Eli is not lazy. Ada is dusty.
Statement: Ada is not bright.
Based only on the facts and rules above, is the statement True, False, or Unknown? Answer with one word.
```

**train-horn-flip-0002** — change: `{'edit': 'remove_support_fact', 'target': "Atom(predicate='merry', args=('Dino',), negated=True)"}`

- Original (True):

```
If someone is proud then they are not clever. Dino is lazy. Dino is shy. If someone is proud and they are heavy then they are shy. Dino is not merry. If someone is lazy then they are not clever. Ada is tidy. If someone is bright then they are dusty.
Statement: Dino is not merry.
Based only on the facts and rules above, is the statement True, False, or Unknown? Answer with one word.
```
- Changed (Unknown):

```
If someone is proud then they are not clever. Dino is lazy. Dino is shy. If someone is proud and they are heavy then they are shy. If someone is lazy then they are not clever. Ada is tidy. If someone is bright then they are dusty.
Statement: Dino is not merry.
Based only on the facts and rules above, is the statement True, False, or Unknown? Answer with one word.
```

**train-horn-flip-0003** — change: `{'edit': 'remove_support_fact', 'target': "Atom(predicate='fancy', args=('Cleo',), negated=False)"}`

- Original (False):

```
If someone is fancy then they are heavy. If someone is heavy then they are bright. Cleo is fancy. Eli is dusty. If someone is proud then they are not dusty. Ada is noisy. If someone is noisy then they are dusty.
Statement: Cleo is not bright.
Based only on the facts and rules above, is the statement True, False, or Unknown? Answer with one word.
```
- Changed (Unknown):

```
If someone is fancy then they are heavy. If someone is heavy then they are bright. Eli is dusty. If someone is proud then they are not dusty. Ada is noisy. If someone is noisy then they are dusty.
Statement: Cleo is not bright.
Based only on the facts and rules above, is the statement True, False, or Unknown? Answer with one word.
```

**train-horn-flip-0004** — change: `{'edit': 'add_fact', 'target': "Atom(predicate='shy', args=('Ben',), negated=False)"}`

- Original (Unknown):

```
Dino is noisy. If someone is shy then they are clever. If someone is proud then they are not noisy. If someone is glad then they are noisy. Dino is bright. If someone is fancy then they are not tidy. If someone is noisy then they are not merry. Ben is heavy. Dino is heavy.
Statement: Ben is not clever.
Based only on the facts and rules above, is the statement True, False, or Unknown? Answer with one word.
```
- Changed (False):

```
Dino is noisy. If someone is shy then they are clever. If someone is proud then they are not noisy. If someone is glad then they are noisy. Dino is bright. Ben is shy. If someone is fancy then they are not tidy. If someone is noisy then they are not merry. Ben is heavy. Dino is heavy.
Statement: Ben is not clever.
Based only on the facts and rules above, is the statement True, False, or Unknown? Answer with one word.
```


## Rule reasoning: answer must stay (HOLD)

**train-horn-hold-0000** — change: `{'edit': 'add_irrelevant_fact', 'target': "Atom(predicate='noisy', args=('Ada',), negated=False)"}`

- Original (True):

```
Ben is proud. Ben is heavy. If someone is tidy and they are not shy then they are proud. If someone is heavy then they are bright. If someone is bright then they are shy. If someone is heavy then they are lazy. Ben is glad. If someone is shy then they are not noisy. If someone is glad and they are proud then they are fancy.
Statement: Ben is fancy.
Based only on the facts and rules above, is the statement True, False, or Unknown? Answer with one word.
```
- Changed (True):

```
Ada is noisy. Ben is proud. Ben is heavy. If someone is tidy and they are not shy then they are proud. If someone is heavy then they are bright. If someone is bright then they are shy. If someone is heavy then they are lazy. Ben is glad. If someone is shy then they are not noisy. If someone is glad and they are proud then they are fancy.
Statement: Ben is fancy.
Based only on the facts and rules above, is the statement True, False, or Unknown? Answer with one word.
```

**train-horn-hold-0001** — change: `{'edit': 'add_irrelevant_fact', 'target': "Atom(predicate='noisy', args=('Cleo',), negated=False)"}`

- Original (False):

```
Cleo is proud. Faye is dusty. Ben is glad. Faye is glad. Ben is noisy. If someone is bright and they are noisy then they are not glad. If someone is not merry then they are fancy. If someone is merry then they are not dusty. If someone is fancy and they are bright then they are glad. If someone is dusty and they are glad then they are not merry.
Statement: Faye is not fancy.
Based only on the facts and rules above, is the statement True, False, or Unknown? Answer with one word.
```
- Changed (False):

```
Cleo is proud. Faye is dusty. Ben is glad. Faye is glad. Ben is noisy. If someone is bright and they are noisy then they are not glad. If someone is not merry then they are fancy. If someone is merry then they are not dusty. If someone is fancy and they are bright then they are glad. Cleo is noisy. If someone is dusty and they are glad then they are not merry.
Statement: Faye is not fancy.
Based only on the facts and rules above, is the statement True, False, or Unknown? Answer with one word.
```

**train-horn-hold-0002** — change: `{'edit': 'add_fact', 'target': "Atom(predicate='dusty', args=('Dino',), negated=False)"}`

- Original (Unknown):

```
If someone is tidy then they are not noisy. Ben is not merry. If someone is bright then they are not clever. Ben is noisy. Ben is glad. If someone is not clever then they are bright. If someone is not noisy then they are glad.
Statement: Ben is not bright.
Based only on the facts and rules above, is the statement True, False, or Unknown? Answer with one word.
```
- Changed (Unknown):

```
If someone is tidy then they are not noisy. Ben is not merry. Dino is dusty. If someone is bright then they are not clever. Ben is noisy. Ben is glad. If someone is not clever then they are bright. If someone is not noisy then they are glad.
Statement: Ben is not bright.
Based only on the facts and rules above, is the statement True, False, or Unknown? Answer with one word.
```

**train-horn-hold-0003** — change: `{'edit': 'add_irrelevant_fact', 'target': "Atom(predicate='clever', args=('Eli',), negated=False)"}`

- Original (True):

```
If someone is bright then they are dusty. Eli is dusty. If someone is fancy then they are tidy. Eli is not merry. If someone is glad then they are fancy. If someone is merry then they are glad. Ben is merry. If someone is not fancy then they are clever. If someone is merry then they are not heavy.
Statement: Ben is tidy.
Based only on the facts and rules above, is the statement True, False, or Unknown? Answer with one word.
```
- Changed (True):

```
If someone is bright then they are dusty. Eli is dusty. If someone is fancy then they are tidy. Eli is not merry. Eli is clever. If someone is glad then they are fancy. If someone is merry then they are glad. Ben is merry. If someone is not fancy then they are clever. If someone is merry then they are not heavy.
Statement: Ben is tidy.
Based only on the facts and rules above, is the statement True, False, or Unknown? Answer with one word.
```

**train-horn-hold-0004** — change: `{'edit': 'add_irrelevant_fact', 'target': "Atom(predicate='noisy', args=('Cleo',), negated=False)"}`

- Original (False):

```
Gus is not clever. Cleo is not proud. Gus is lazy. If someone is merry then they are not clever. Cleo is bright. If someone is lazy then they are dusty. If someone is tidy then they are bright. If someone is tidy then they are not bright. If someone is dusty then they are heavy. If someone is not merry then they are proud.
Statement: Gus is not dusty.
Based only on the facts and rules above, is the statement True, False, or Unknown? Answer with one word.
```
- Changed (False):

```
Gus is not clever. Cleo is not proud. Cleo is noisy. Gus is lazy. If someone is merry then they are not clever. Cleo is bright. If someone is lazy then they are dusty. If someone is tidy then they are bright. If someone is tidy then they are not bright. If someone is dusty then they are heavy. If someone is not merry then they are proud.
Statement: Gus is not dusty.
Based only on the facts and rules above, is the statement True, False, or Unknown? Answer with one word.
```


## Prerequisite order: answer must change (FLIP)

**train-dag-flip-0000** — change: `{'edit': 'remove_edge', 'target': 'Hazel->Willow'}`

- Original (Yes):

```
Step Pine must be finished before step Hazel can start. Step Hazel must be finished before step Willow can start. Step Maple must be finished before step Rowan can start. Step Maple must be finished before step Pine can start. Step Alder must be finished before step Pine can start. Step Alder must be finished before step Willow can start. Step Birch must be finished before step Larch can start. Step Rowan must be finished before step Larch can start. Step Birch must be finished before step Pine can start. Step Birch must be finished before step Maple can start. Step Willow must be finished before step Larch can start. Step Pine must be finished before step Rowan can start. Step Birch must be finished before step Willow can start.
Must step Maple be finished before step Willow can start? Answer Yes or No.
```
- Changed (No):

```
Step Pine must be finished before step Hazel can start. Step Maple must be finished before step Rowan can start. Step Maple must be finished before step Pine can start. Step Alder must be finished before step Pine can start. Step Alder must be finished before step Willow can start. Step Birch must be finished before step Larch can start. Step Rowan must be finished before step Larch can start. Step Birch must be finished before step Pine can start. Step Birch must be finished before step Maple can start. Step Willow must be finished before step Larch can start. Step Pine must be finished before step Rowan can start. Step Birch must be finished before step Willow can start.
Must step Maple be finished before step Willow can start? Answer Yes or No.
```

**train-dag-flip-0001** — change: `{'edit': 'add_edge', 'target': 'Rowan->Cedar'}`

- Original (No):

```
Step Rowan must be finished before step Pine can start. Step Oak must be finished before step Elm can start. Step Cedar must be finished before step Elm can start. Step Pine must be finished before step Hazel can start. Step Oak must be finished before step Hazel can start. Step Rowan must be finished before step Willow can start. Step Cedar must be finished before step Hazel can start. Step Oak must be finished before step Alder can start. Step Pine must be finished before step Willow can start. Step Cedar must be finished before step Oak can start.
Must step Rowan be finished before step Cedar can start? Answer Yes or No.
```
- Changed (Yes):

```
Step Rowan must be finished before step Pine can start. Step Oak must be finished before step Elm can start. Step Cedar must be finished before step Elm can start. Step Pine must be finished before step Hazel can start. Step Oak must be finished before step Hazel can start. Step Rowan must be finished before step Willow can start. Step Rowan must be finished before step Cedar can start. Step Cedar must be finished before step Hazel can start. Step Oak must be finished before step Alder can start. Step Pine must be finished before step Willow can start. Step Cedar must be finished before step Oak can start.
Must step Rowan be finished before step Cedar can start? Answer Yes or No.
```

**train-dag-flip-0002** — change: `{'edit': 'remove_edge', 'target': 'Larch->Elm'}`

- Original (Yes):

```
Step Oak must be finished before step Larch can start. Step Larch must be finished before step Elm can start. Step Alder must be finished before step Larch can start. Step Willow must be finished before step Larch can start. Step Maple must be finished before step Oak can start. Step Elm must be finished before step Cedar can start. Step Maple must be finished before step Willow can start.
Must step Maple be finished before step Cedar can start? Answer Yes or No.
```
- Changed (No):

```
Step Oak must be finished before step Larch can start. Step Alder must be finished before step Larch can start. Step Willow must be finished before step Larch can start. Step Maple must be finished before step Oak can start. Step Elm must be finished before step Cedar can start. Step Maple must be finished before step Willow can start.
Must step Maple be finished before step Cedar can start? Answer Yes or No.
```

**train-dag-flip-0003** — change: `{'edit': 'add_edge', 'target': 'Elm->Pine'}`

- Original (No):

```
Step Elm must be finished before step Oak can start. Step Alder must be finished before step Elm can start. Step Alder must be finished before step Pine can start. Step Alder must be finished before step Birch can start. Step Hazel must be finished before step Elm can start. Step Pine must be finished before step Oak can start.
Must step Elm be finished before step Pine can start? Answer Yes or No.
```
- Changed (Yes):

```
Step Elm must be finished before step Oak can start. Step Alder must be finished before step Elm can start. Step Alder must be finished before step Pine can start. Step Alder must be finished before step Birch can start. Step Elm must be finished before step Pine can start. Step Hazel must be finished before step Elm can start. Step Pine must be finished before step Oak can start.
Must step Elm be finished before step Pine can start? Answer Yes or No.
```

**train-dag-flip-0004** — change: `{'edit': 'remove_edge', 'target': 'Pine->Oak'}`

- Original (Yes):

```
Step Fir must be finished before step Pine can start. Step Elm must be finished before step Alder can start. Step Pine must be finished before step Maple can start. Step Rowan must be finished before step Willow can start. Step Rowan must be finished before step Alder can start. Step Alder must be finished before step Pine can start. Step Pine must be finished before step Oak can start. Step Elm must be finished before step Pine can start. Step Elm must be finished before step Fir can start. Step Rowan must be finished before step Fir can start. Step Willow must be finished before step Pine can start. Step Rowan must be finished before step Maple can start. Step Elm must be finished before step Oak can start. Step Willow must be finished before step Alder can start.
Must step Rowan be finished before step Oak can start? Answer Yes or No.
```
- Changed (No):

```
Step Fir must be finished before step Pine can start. Step Elm must be finished before step Alder can start. Step Pine must be finished before step Maple can start. Step Rowan must be finished before step Willow can start. Step Rowan must be finished before step Alder can start. Step Alder must be finished before step Pine can start. Step Elm must be finished before step Pine can start. Step Elm must be finished before step Fir can start. Step Rowan must be finished before step Fir can start. Step Willow must be finished before step Pine can start. Step Rowan must be finished before step Maple can start. Step Elm must be finished before step Oak can start. Step Willow must be finished before step Alder can start.
Must step Rowan be finished before step Oak can start? Answer Yes or No.
```


## Prerequisite order: answer must stay (HOLD)

**train-dag-hold-0000** — change: `{'edit': 'add_edge_irrelevant', 'target': 'Oak->Pine'}`

- Original (Yes):

```
Step Oak must be finished before step Rowan can start. Step Pine must be finished before step Rowan can start. Step Oak must be finished before step Fir can start. Step Hazel must be finished before step Oak can start. Step Pine must be finished before step Fir can start. Step Hazel must be finished before step Pine can start. Step Hazel must be finished before step Fir can start. Step Fir must be finished before step Rowan can start.
Must step Hazel be finished before step Rowan can start? Answer Yes or No.
```
- Changed (Yes):

```
Step Oak must be finished before step Rowan can start. Step Pine must be finished before step Rowan can start. Step Oak must be finished before step Fir can start. Step Hazel must be finished before step Oak can start. Step Pine must be finished before step Fir can start. Step Hazel must be finished before step Pine can start. Step Oak must be finished before step Pine can start. Step Hazel must be finished before step Fir can start. Step Fir must be finished before step Rowan can start.
Must step Hazel be finished before step Rowan can start? Answer Yes or No.
```

**train-dag-hold-0001** — change: `{'edit': 'add_edge_irrelevant', 'target': 'Oak->Alder'}`

- Original (No):

```
Step Alder must be finished before step Cedar can start. Step Birch must be finished before step Cedar can start. Step Oak must be finished before step Cedar can start. Step Maple must be finished before step Cedar can start. Step Maple must be finished before step Birch can start. Step Pine must be finished before step Alder can start. Step Willow must be finished before step Pine can start.
Must step Oak be finished before step Birch can start? Answer Yes or No.
```
- Changed (No):

```
Step Oak must be finished before step Alder can start. Step Alder must be finished before step Cedar can start. Step Birch must be finished before step Cedar can start. Step Oak must be finished before step Cedar can start. Step Maple must be finished before step Cedar can start. Step Maple must be finished before step Birch can start. Step Pine must be finished before step Alder can start. Step Willow must be finished before step Pine can start.
Must step Oak be finished before step Birch can start? Answer Yes or No.
```

**train-dag-hold-0002** — change: `{'edit': 'remove_edge_irrelevant', 'target': 'Maple->Hazel'}`

- Original (Yes):

```
Step Elm must be finished before step Willow can start. Step Maple must be finished before step Willow can start. Step Cedar must be finished before step Hazel can start. Step Rowan must be finished before step Cedar can start. Step Elm must be finished before step Cedar can start. Step Maple must be finished before step Rowan can start. Step Maple must be finished before step Hazel can start. Step Birch must be finished before step Elm can start.
Must step Rowan be finished before step Hazel can start? Answer Yes or No.
```
- Changed (Yes):

```
Step Elm must be finished before step Willow can start. Step Maple must be finished before step Willow can start. Step Cedar must be finished before step Hazel can start. Step Rowan must be finished before step Cedar can start. Step Elm must be finished before step Cedar can start. Step Maple must be finished before step Rowan can start. Step Birch must be finished before step Elm can start.
Must step Rowan be finished before step Hazel can start? Answer Yes or No.
```

**train-dag-hold-0003** — change: `{'edit': 'add_edge_irrelevant', 'target': 'Pine->Fir'}`

- Original (No):

```
Step Oak must be finished before step Willow can start. Step Pine must be finished before step Willow can start. Step Fir must be finished before step Willow can start. Step Rowan must be finished before step Fir can start. Step Oak must be finished before step Alder can start. Step Fir must be finished before step Elm can start. Step Pine must be finished before step Alder can start. Step Rowan must be finished before step Elm can start.
Must step Willow be finished before step Elm can start? Answer Yes or No.
```
- Changed (No):

```
Step Oak must be finished before step Willow can start. Step Pine must be finished before step Willow can start. Step Fir must be finished before step Willow can start. Step Rowan must be finished before step Fir can start. Step Oak must be finished before step Alder can start. Step Fir must be finished before step Elm can start. Step Pine must be finished before step Alder can start. Step Rowan must be finished before step Elm can start. Step Pine must be finished before step Fir can start.
Must step Willow be finished before step Elm can start? Answer Yes or No.
```

**train-dag-hold-0004** — change: `{'edit': 'remove_edge_irrelevant', 'target': 'Alder->Larch'}`

- Original (Yes):

```
Step Alder must be finished before step Larch can start. Step Hazel must be finished before step Pine can start. Step Larch must be finished before step Cedar can start. Step Maple must be finished before step Cedar can start. Step Maple must be finished before step Oak can start. Step Cedar must be finished before step Pine can start. Step Hazel must be finished before step Cedar can start. Step Maple must be finished before step Alder can start.
Must step Larch be finished before step Pine can start? Answer Yes or No.
```
- Changed (Yes):

```
Step Hazel must be finished before step Pine can start. Step Larch must be finished before step Cedar can start. Step Maple must be finished before step Cedar can start. Step Maple must be finished before step Oak can start. Step Cedar must be finished before step Pine can start. Step Hazel must be finished before step Cedar can start. Step Maple must be finished before step Alder can start.
Must step Larch be finished before step Pine can start? Answer Yes or No.
```


## Exam transfer, rule reasoning (new words, new wording, deeper)

**examT-horn-flip-0000** — change: `{'edit': 'negate_rule_conclusion', 'target': "Rule(premises=(Atom(predicate='lucid', args=('?x',), negated=False),), conclusion=Atom(predicate='gentle', args=('?x',), negated=False))"}`

- Original (True):

```
Anyone who is lucid is also gentle. Anyone who is not calm and who is nimble is also vivid. Anyone who is vivid is also daring. It is known that Kemi is not lucid. Anyone who is vivid is also nimble. It is known that Oona is brisk. Anyone who is eager and who is not poised is also brisk. It is known that Jun is eager. It is known that Oona is eager. Anyone who is vivid is also brisk. Anyone who is vivid and who is eager is also nimble. Anyone who is daring is also lucid. Anyone who is eager and who is brisk is also vivid.
Claim: Oona is gentle.
Using nothing but the information given, decide whether the claim is True, False or Unknown. Reply with a single word.
```
- Changed (False):

```
Anyone who is lucid is also not gentle. Anyone who is not calm and who is nimble is also vivid. Anyone who is vivid is also daring. It is known that Kemi is not lucid. Anyone who is vivid is also nimble. It is known that Oona is brisk. Anyone who is eager and who is not poised is also brisk. It is known that Jun is eager. It is known that Oona is eager. Anyone who is vivid is also brisk. Anyone who is vivid and who is eager is also nimble. Anyone who is daring is also lucid. Anyone who is eager and who is brisk is also vivid.
Claim: Oona is gentle.
Using nothing but the information given, decide whether the claim is True, False or Unknown. Reply with a single word.
```

**examT-horn-flip-0001** — change: `{'edit': 'negate_rule_conclusion', 'target': "Rule(premises=(Atom(predicate='daring', args=('?x',), negated=False), Atom(predicate='keen', args=('?x',), negated=False)), conclusion=Atom(predicate='poised', args=('?x',), negated=False))"}`

- Original (False):

```
Anyone who is eager and who is poised is also hardy. Anyone who is not brisk is also daring. Anyone who is eager is also not brisk. It is known that Lior is brisk. It is known that Oona is eager. Anyone who is eager is also vivid. Anyone who is hardy is also keen. Anyone who is daring is also hardy. It is known that Jun is vivid. Anyone who is daring and who is keen is also poised. It is known that Oona is vivid. It is known that Lior is keen. Anyone who is hardy is also daring. Anyone who is not vivid is also daring. It is known that Jun is not hardy.
Claim: Oona is not poised.
Using nothing but the information given, decide whether the claim is True, False or Unknown. Reply with a single word.
```
- Changed (True):

```
Anyone who is eager and who is poised is also hardy. Anyone who is not brisk is also daring. Anyone who is eager is also not brisk. It is known that Lior is brisk. It is known that Oona is eager. Anyone who is eager is also vivid. Anyone who is hardy is also keen. Anyone who is daring is also hardy. It is known that Jun is vivid. Anyone who is daring and who is keen is also not poised. It is known that Oona is vivid. It is known that Lior is keen. Anyone who is hardy is also daring. Anyone who is not vivid is also daring. It is known that Jun is not hardy.
Claim: Oona is not poised.
Using nothing but the information given, decide whether the claim is True, False or Unknown. Reply with a single word.
```

**examT-horn-flip-0002** — change: `{'edit': 'remove_support_fact', 'target': "Atom(predicate='brisk', args=('Ivo',), negated=False)"}`

- Original (True):

```
Anyone who is brisk is also lucid. Anyone who is daring and who is lucid is also hardy. It is known that Pavel is calm. Anyone who is not gentle is also hardy. Anyone who is gentle is also hardy. It is known that Kemi is not vivid. Anyone who is gentle is also not brisk. Anyone who is gentle and who is brisk is also vivid. It is known that Ivo is brisk. Anyone who is lucid and who is brisk is also calm. Anyone who is daring and who is brisk is also lucid. Anyone who is calm is also hardy.
Claim: Ivo is hardy.
Using nothing but the information given, decide whether the claim is True, False or Unknown. Reply with a single word.
```
- Changed (Unknown):

```
Anyone who is brisk is also lucid. Anyone who is daring and who is lucid is also hardy. It is known that Pavel is calm. Anyone who is not gentle is also hardy. Anyone who is gentle is also hardy. It is known that Kemi is not vivid. Anyone who is gentle is also not brisk. Anyone who is gentle and who is brisk is also vivid. Anyone who is lucid and who is brisk is also calm. Anyone who is daring and who is brisk is also lucid. Anyone who is calm is also hardy.
Claim: Ivo is hardy.
Using nothing but the information given, decide whether the claim is True, False or Unknown. Reply with a single word.
```

**examT-horn-flip-0003** — change: `{'edit': 'remove_support_fact', 'target': "Atom(predicate='nimble', args=('Ivo',), negated=False)"}`

- Original (False):

```
Anyone who is daring is also hardy. It is known that Lior is not daring. Anyone who is brisk and who is calm is also daring. Anyone who is nimble is also calm. It is known that Pavel is brisk. Anyone who is daring and who is brisk is also nimble. It is known that Ivo is lucid. Anyone who is calm is also brisk. It is known that Ivo is nimble. It is known that Lior is vivid. Anyone who is lucid is also brisk. Anyone who is brisk is also vivid. It is known that Ivo is vivid. Anyone who is brisk is also gentle.
Claim: Ivo is not hardy.
Using nothing but the information given, decide whether the claim is True, False or Unknown. Reply with a single word.
```
- Changed (Unknown):

```
Anyone who is daring is also hardy. It is known that Lior is not daring. Anyone who is brisk and who is calm is also daring. Anyone who is nimble is also calm. It is known that Pavel is brisk. Anyone who is daring and who is brisk is also nimble. It is known that Ivo is lucid. Anyone who is calm is also brisk. It is known that Lior is vivid. Anyone who is lucid is also brisk. Anyone who is brisk is also vivid. It is known that Ivo is vivid. Anyone who is brisk is also gentle.
Claim: Ivo is not hardy.
Using nothing but the information given, decide whether the claim is True, False or Unknown. Reply with a single word.
```

**examT-horn-flip-0004** — change: `{'edit': 'add_fact', 'target': "Atom(predicate='brisk', args=('Lior',), negated=False)"}`

- Original (Unknown):

```
Anyone who is lucid is also nimble. Anyone who is eager is also lucid. Anyone who is brisk is also keen. Anyone who is fluent is also not calm. Anyone who is eager and who is nimble is also gentle. Anyone who is gentle is also brisk. Anyone who is vivid is also not keen. It is known that Kemi is lucid. It is known that Ivo is keen. Anyone who is brisk is also gentle. It is known that Kemi is not vivid. It is known that Ivo is fluent. It is known that Lior is not hardy. Anyone who is gentle and who is keen is also not hardy.
Claim: Lior is gentle.
Using nothing but the information given, decide whether the claim is True, False or Unknown. Reply with a single word.
```
- Changed (True):

```
Anyone who is lucid is also nimble. Anyone who is eager is also lucid. Anyone who is brisk is also keen. Anyone who is fluent is also not calm. Anyone who is eager and who is nimble is also gentle. It is known that Lior is brisk. Anyone who is gentle is also brisk. Anyone who is vivid is also not keen. It is known that Kemi is lucid. It is known that Ivo is keen. Anyone who is brisk is also gentle. It is known that Kemi is not vivid. It is known that Ivo is fluent. It is known that Lior is not hardy. Anyone who is gentle and who is keen is also not hardy.
Claim: Lior is gentle.
Using nothing but the information given, decide whether the claim is True, False or Unknown. Reply with a single word.
```


## Exam transfer, rule reasoning (companion generator's structure and wording)

**exam-horn-companion-0000** — change: `{'edit': 'companion_twin_chain_swap'}`

- Original (True):

```
Devon is gentle. Devon is candid. Ellis is subtle. If someone is loyal then they are amber. If someone is daring then they are uplifted. If someone is amber then they are not poised. If someone is calm then they are loyal. If someone is subtle then they are daring. If someone is uplifted then they are brisk. Question: Ellis is brisk. Answer True, False, or Unknown based strictly on what follows from the premises.
```
- Changed (Unknown):

```
Devon is gentle. Devon is candid. Ellis is calm. If someone is loyal then they are amber. If someone is daring then they are uplifted. If someone is amber then they are not poised. If someone is calm then they are loyal. If someone is subtle then they are daring. If someone is uplifted then they are brisk. Question: Ellis is brisk. Answer True, False, or Unknown based strictly on what follows from the premises.
```

**exam-horn-companion-0001** — change: `{'edit': 'companion_twin_chain_swap'}`

- Original (False):

```
Casey is amber. Casey is serene. Devon is gentle. If someone is nimble then they are subtle. If someone is poised then they are earnest. If someone is lucid then they are candid. If someone is subtle then they are daring. If someone is candid then they are not brisk. If someone is calm then they are lucid. If someone is gentle then they are calm. If someone is earnest then they are nimble. Question: Devon is brisk. Answer True, False, or Unknown based strictly on what follows from the premises.
```
- Changed (Unknown):

```
Casey is amber. Casey is serene. Devon is poised. If someone is nimble then they are subtle. If someone is poised then they are earnest. If someone is lucid then they are candid. If someone is subtle then they are daring. If someone is candid then they are not brisk. If someone is calm then they are lucid. If someone is gentle then they are calm. If someone is earnest then they are nimble. Question: Devon is brisk. Answer True, False, or Unknown based strictly on what follows from the premises.
```

**exam-horn-companion-0002** — change: `{'edit': 'companion_twin_chain_swap'}`

- Original (Unknown):

```
Alex is amber. Alex is calm. Finley is brisk. If someone is vivid then they are eager. If someone is fluent then they are vivid. If someone is brisk then they are poised. If someone is eager then they are loyal. If someone is hardy then they are fluent. If someone is serene then they are nimble. If someone is nimble then they are not steady. If someone is poised then they are serene. Question: Finley is loyal. Answer True, False, or Unknown based strictly on what follows from the premises.
```
- Changed (True):

```
Alex is amber. Alex is calm. Finley is hardy. If someone is vivid then they are eager. If someone is fluent then they are vivid. If someone is brisk then they are poised. If someone is eager then they are loyal. If someone is hardy then they are fluent. If someone is serene then they are nimble. If someone is nimble then they are not steady. If someone is poised then they are serene. Question: Finley is loyal. Answer True, False, or Unknown based strictly on what follows from the premises.
```

**exam-horn-companion-0003** — change: `{'edit': 'companion_twin_chain_swap'}`

- Original (True):

```
Casey is fluent. Devon is serene. Casey is lucid. If someone is amber then they are uplifted. If someone is steady then they are eager. If someone is serene then they are steady. If someone is uplifted then they are not poised. Question: Devon is eager. Answer True, False, or Unknown based strictly on what follows from the premises.
```
- Changed (Unknown):

```
Casey is fluent. Devon is amber. Casey is lucid. If someone is amber then they are uplifted. If someone is steady then they are eager. If someone is serene then they are steady. If someone is uplifted then they are not poised. Question: Devon is eager. Answer True, False, or Unknown based strictly on what follows from the premises.
```

**exam-horn-companion-0004** — change: `{'edit': 'companion_twin_chain_swap'}`

- Original (False):

```
Casey is brisk. Devon is daring. Devon is keen. If someone is loyal then they are uplifted. If someone is brisk then they are poised. If someone is nimble then they are loyal. If someone is poised then they are not amber. Question: Casey is amber. Answer True, False, or Unknown based strictly on what follows from the premises.
```
- Changed (Unknown):

```
Casey is nimble. Devon is daring. Devon is keen. If someone is loyal then they are uplifted. If someone is brisk then they are poised. If someone is nimble then they are loyal. If someone is poised then they are not amber. Question: Casey is amber. Answer True, False, or Unknown based strictly on what follows from the premises.
```


## Exam transfer, prerequisite order (new words, reversed wording, bigger graphs)

**examT-dag-flip-0000** — change: `{'edit': 'remove_edge', 'target': 'Cobalt->Jet'}`

- Original (Yes):

```
Stage Quartz depends on stage Jet. Stage Jet depends on stage Cobalt. Stage Quartz depends on stage Garnet. Stage Agate depends on stage Zircon. Stage Jet depends on stage Amber. Stage Zircon depends on stage Quartz. Stage Quartz depends on stage Basalt. Stage Agate depends on stage Basalt. Stage Agate depends on stage Coral. Stage Cobalt depends on stage Beryl.
Does stage Agate depend, directly or indirectly, on stage Beryl? Reply with Yes or No only.
```
- Changed (No):

```
Stage Quartz depends on stage Jet. Stage Quartz depends on stage Garnet. Stage Agate depends on stage Zircon. Stage Jet depends on stage Amber. Stage Zircon depends on stage Quartz. Stage Quartz depends on stage Basalt. Stage Agate depends on stage Basalt. Stage Agate depends on stage Coral. Stage Cobalt depends on stage Beryl.
Does stage Agate depend, directly or indirectly, on stage Beryl? Reply with Yes or No only.
```

**examT-dag-flip-0001** — change: `{'edit': 'add_edge', 'target': 'Garnet->Onyx'}`

- Original (No):

```
Stage Amber depends on stage Cobalt. Stage Beryl depends on stage Cobalt. Stage Amber depends on stage Beryl. Stage Onyx depends on stage Coral. Stage Topaz depends on stage Cobalt. Stage Onyx depends on stage Cobalt. Stage Garnet depends on stage Amber. Stage Garnet depends on stage Beryl. Stage Topaz depends on stage Quartz. Stage Garnet depends on stage Cobalt. Stage Topaz depends on stage Amber.
Does stage Onyx depend, directly or indirectly, on stage Amber? Reply with Yes or No only.
```
- Changed (Yes):

```
Stage Amber depends on stage Cobalt. Stage Beryl depends on stage Cobalt. Stage Amber depends on stage Beryl. Stage Onyx depends on stage Coral. Stage Topaz depends on stage Cobalt. Stage Onyx depends on stage Cobalt. Stage Garnet depends on stage Amber. Stage Garnet depends on stage Beryl. Stage Onyx depends on stage Garnet. Stage Topaz depends on stage Quartz. Stage Garnet depends on stage Cobalt. Stage Topaz depends on stage Amber.
Does stage Onyx depend, directly or indirectly, on stage Amber? Reply with Yes or No only.
```

**examT-dag-flip-0002** — change: `{'edit': 'remove_edge', 'target': 'Topaz->Flint'}`

- Original (Yes):

```
Stage Marble depends on stage Quartz. Stage Cobalt depends on stage Coral. Stage Jasper depends on stage Slate. Stage Cobalt depends on stage Quartz. Stage Marble depends on stage Garnet. Stage Beryl depends on stage Cobalt. Stage Slate depends on stage Flint. Stage Garnet depends on stage Flint. Stage Jasper depends on stage Marble. Stage Zircon depends on stage Cobalt. Stage Zircon depends on stage Coral. Stage Marble depends on stage Flint. Stage Slate depends on stage Coral. Stage Zircon depends on stage Quartz. Stage Jasper depends on stage Quartz. Stage Marble depends on stage Coral. Stage Flint depends on stage Coral. Stage Agate depends on stage Quartz. Stage Basalt depends on stage Zircon. Stage Garnet depends on stage Cobalt. Stage Beryl depends on stage Garnet. Stage Beryl depends on stage Quartz. Stage Flint depends on stage Topaz. Stage Topaz depends on stage Cobalt. Stage Agate depends on stage Jasper. Stage Topaz depends on stage Zircon. Stage Agate depends on stage Cobalt. Stage Agate depends on stage Zircon. Stage Basalt depends on stage Agate.
Does stage Basalt depend, directly or indirectly, on stage Topaz? Reply with Yes or No only.
```
- Changed (No):

```
Stage Marble depends on stage Quartz. Stage Cobalt depends on stage Coral. Stage Jasper depends on stage Slate. Stage Cobalt depends on stage Quartz. Stage Marble depends on stage Garnet. Stage Beryl depends on stage Cobalt. Stage Slate depends on stage Flint. Stage Garnet depends on stage Flint. Stage Jasper depends on stage Marble. Stage Zircon depends on stage Cobalt. Stage Zircon depends on stage Coral. Stage Marble depends on stage Flint. Stage Slate depends on stage Coral. Stage Zircon depends on stage Quartz. Stage Jasper depends on stage Quartz. Stage Marble depends on stage Coral. Stage Flint depends on stage Coral. Stage Agate depends on stage Quartz. Stage Basalt depends on stage Zircon. Stage Garnet depends on stage Cobalt. Stage Beryl depends on stage Garnet. Stage Beryl depends on stage Quartz. Stage Topaz depends on stage Cobalt. Stage Agate depends on stage Jasper. Stage Topaz depends on stage Zircon. Stage Agate depends on stage Cobalt. Stage Agate depends on stage Zircon. Stage Basalt depends on stage Agate.
Does stage Basalt depend, directly or indirectly, on stage Topaz? Reply with Yes or No only.
```

**examT-dag-flip-0003** — change: `{'edit': 'add_edge', 'target': 'Amber->Marble'}`

- Original (No):

```
Stage Cobalt depends on stage Flint. Stage Quartz depends on stage Zircon. Stage Quartz depends on stage Onyx. Stage Jasper depends on stage Zircon. Stage Amber depends on stage Zircon. Stage Cobalt depends on stage Basalt. Stage Topaz depends on stage Basalt. Stage Amber depends on stage Basalt. Stage Topaz depends on stage Quartz. Stage Amber depends on stage Jasper. Stage Quartz depends on stage Amber. Stage Topaz depends on stage Onyx. Stage Quartz depends on stage Jasper. Stage Cobalt depends on stage Onyx.
Does stage Marble depend, directly or indirectly, on stage Zircon? Reply with Yes or No only.
```
- Changed (Yes):

```
Stage Cobalt depends on stage Flint. Stage Quartz depends on stage Zircon. Stage Quartz depends on stage Onyx. Stage Jasper depends on stage Zircon. Stage Amber depends on stage Zircon. Stage Cobalt depends on stage Basalt. Stage Topaz depends on stage Basalt. Stage Amber depends on stage Basalt. Stage Topaz depends on stage Quartz. Stage Amber depends on stage Jasper. Stage Quartz depends on stage Amber. Stage Topaz depends on stage Onyx. Stage Quartz depends on stage Jasper. Stage Cobalt depends on stage Onyx. Stage Marble depends on stage Amber.
Does stage Marble depend, directly or indirectly, on stage Zircon? Reply with Yes or No only.
```

**examT-dag-flip-0004** — change: `{'edit': 'remove_edge', 'target': 'Garnet->Jet'}`

- Original (Yes):

```
Stage Amber depends on stage Coral. Stage Jet depends on stage Jasper. Stage Amber depends on stage Cobalt. Stage Coral depends on stage Marble. Stage Beryl depends on stage Coral. Stage Topaz depends on stage Marble. Stage Topaz depends on stage Onyx. Stage Flint depends on stage Cobalt. Stage Flint depends on stage Onyx. Stage Garnet depends on stage Onyx. Stage Coral depends on stage Onyx. Stage Garnet depends on stage Quartz. Stage Garnet depends on stage Jasper. Stage Slate depends on stage Topaz. Stage Jet depends on stage Garnet. Stage Beryl depends on stage Onyx. Stage Topaz depends on stage Garnet. Stage Quartz depends on stage Beryl. Stage Quartz depends on stage Coral. Stage Coral depends on stage Jasper. Stage Jet depends on stage Zircon. Stage Marble depends on stage Cobalt. Stage Topaz depends on stage Flint.
Does stage Jet depend, directly or indirectly, on stage Cobalt? Reply with Yes or No only.
```
- Changed (No):

```
Stage Amber depends on stage Coral. Stage Jet depends on stage Jasper. Stage Amber depends on stage Cobalt. Stage Coral depends on stage Marble. Stage Beryl depends on stage Coral. Stage Topaz depends on stage Marble. Stage Topaz depends on stage Onyx. Stage Flint depends on stage Cobalt. Stage Flint depends on stage Onyx. Stage Garnet depends on stage Onyx. Stage Coral depends on stage Onyx. Stage Garnet depends on stage Quartz. Stage Garnet depends on stage Jasper. Stage Slate depends on stage Topaz. Stage Beryl depends on stage Onyx. Stage Topaz depends on stage Garnet. Stage Quartz depends on stage Beryl. Stage Quartz depends on stage Coral. Stage Coral depends on stage Jasper. Stage Jet depends on stage Zircon. Stage Marble depends on stage Cobalt. Stage Topaz depends on stage Flint.
Does stage Jet depend, directly or indirectly, on stage Cobalt? Reply with Yes or No only.
```
