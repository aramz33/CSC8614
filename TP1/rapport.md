# TP1 - Modèles de langage

**Auteur** : Adam Ramsis

## Environnement

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r TP1/requirements.txt
```

| Composant | Version |
|-----------|---------|
| OS | macOS (Darwin 24.6.0) |
| Python | 3.14.0 |
| transformers | 5.0.0 |
| torch | 2.10.0 |
| plotly | 6.5.2 |
| scikit-learn | 1.8.0 |

**Seed** : 42

---

## Exercice 2 

### Question 2.a

**Phrase** : `"Artificial intelligence is metamorphosing the world!"`

**Output** :
```terminaloutput
['Art', 'ificial', 'Ġintelligence', 'Ġis', 'Ġmet', 'amorph', 'osing', 'Ġthe', 'Ġworld', '!']
```

**Explication du symbole spéciale** :

Le symbole speciale représente un espace précédant le token.  Ce mécanisme garantit la reconstruction exacte du texte original lors du décodage.

![Capture d'écran Question 2.a](img/ex2a_tokens.png)

### Question 2.b 

| Token | ID |
|-------|------|
| `'Art'` | 8001 |
| `'ificial'` | 9542 |
| `' intelligence'` | 4430 |
| `' is'` | 318 |
| `' met'` | 1138 |
| `'amorph'` | 37670 |

**Tokens** = texte (strings) | **Token IDs** = indices numériques dans le vocabulaire

### Question 2.c 

1. Mots fréquents → token unique (`Ġthe`, `Ġis`)
2. Mots rares → sous-mots (`metamorphosing` → 3 tokens)
3. Ponctuation séparée (`!` → ID 0)

### Question 2.d : Mot long

`antidisestablishmentarianism` → `['ant', 'idis', 'establishment', 'arian', 'ism']`

**5 sous-tokens** : BPE décompose en fragments connus (préfixes, suffixes, mots courants).

---

## Exercice 3 
### Question 3.a 

```
Shape position embeddings: torch.Size([1024, 768])
n_embd: 768
n_positions: 1024
```

**Interprétation de la shape `[1024, 768]`** :

- **1024** : nombre de positions dans une séquence (une ligne par position)
- **768** : dimension de l'embedding (chaque position = vecteur de 768 valeurs)

**Signification de `n_positions` pour un modèle causal** :

`n_positions = 1024` est le **contexte maximum** : GPT-2 peut traiter jusqu'à 1024 tokens dans une séquence. Au-delà, il faut tronquer ou découper en morceaux. C'est une limite fixe car le modèle n'a pas d'embeddings positionnels au-delà de cette longueur.

### Question 3.b 

![PCA 0-50](img/newplot.png)

**Description de la visualisation** :

Le nuage de points forme une **trajectoire continue en courbe/spirale**. Les positions adjacentes sont proches dans l'espace (5 et 6 se touchent presque), formant une courbe lisse. On ne voit pas de groupes distincts mais une progression régulière de 0 à 49, avec un espacement à peu près constant. Cela montre que le modèle a appris une représentation ordonnée où les positions proches ont des vecteurs similaires.

**Intérêt de la PCA** :

La PCA réduit les 768 dimensions originales (impossibles à visualiser) en 2D tout en gardant la structure principale. Ça permet de voir que les positions forment bien une séquence continue et non des groupes aléatoires.

### Question 3.c

![PCA 0-200](img/newplot(1).png)

**Comparaison (0-50) vs (0-200)** :

La structure en spirale/courbe continue jusqu'à 200. Avec 4× plus de points, c'est plus dense visuellement mais reste lisible. La courbure est plus prononcée, montrant que l'évolution n'est pas linéaire. L'espacement reste régulier même aux positions éloignées (150-200).

**Hypothèse sur la représentation des positions** :

GPT-2 utilise des embeddings positionnels **appris** (pas des encodages sinusoïdaux fixes comme le Transformer original). La spirale continue montre que :
- Le modèle a appris une fonction smooth : positions proches → vecteurs proches
- La relation est non-linéaire (d'où la courbure)
- L'ordre séquentiel est préservé : la trajectoire suit 0 → 1 → 2 → ... sans jamais revenir en arrière
- Cette approche flexible permet au modèle d'adapter les représentations aux patterns des données d'entraînement

---

## Exercice 4 

### Question 4.a 

**Phrase** : `"Artificial intelligence is fascinating."`

**Sortie** :
```terminaloutput
1 'ificial' 1.920e-05
2 ' intelligence' 1.504e-01
3 ' is' 1.955e-01
4 ' fascinating' 6.504e-04
5 '.' 1.773e-01
```

**Explication de l'alignement** :

On lit la probabilité du token `t` dans les logits à la position `t-1` car GPT-2 est un modèle **causal** (autorégressif). Les logits à la position `t-1` représentent la distribution de probabilité pour le token suivant, basée uniquement sur le contexte précédent (tokens 0 à t-1). Concrètement :
- Pour prédire le token à position 1 (`'ificial'`), le modèle utilise seulement le token 0 (`'Art'`)
- Pour prédire le token à position 2 (`' intelligence'`), il utilise les tokens 0-1 (`'Art', 'ificial'`)
- Et ainsi de suite...

C'est l'essence du masquage causal : le modèle ne peut pas "voir" les tokens futurs.

### Question 4.b 

**Résultats** :
```terminaloutput
total_logp: -23.454951286315918
avg_neg_logp: 4.690990257263183
perplexity: 108.96
```

**Interprétation de la perplexité** :

La perplexité mesure à quel point le modèle est "surpris" par la séquence. Une perplexité de 108.96 signifie qu'en moyenne, à chaque position, le modèle hésite entre environ 109 tokens plausibles. Plus formellement :
- Une perplexité faible (proche de 1) = le modèle est très confiant, la séquence est prévisible
- Une perplexité élevée = le modèle est incertain, beaucoup de tokens semblent possibles
- Ici, 108.96 est modérée : la phrase est grammaticalement correcte et sémantiquement cohérente, mais certains mots comme "fascinating" sont moins prévisibles (proba de 6.5e-04 seulement)

La perplexité est l'exponentielle de la log-probabilité négative moyenne, ce qui la rend interprétable comme un "nombre de choix équiprobables".

### Question 4.c 

**Résultats des deux phrases :**

| Phrase | Perplexité |
|--------|------------|
| `"Artificial intelligence is fascinating."` | 108.96 |
| `"Artificial fascinating intelligence is."` | 4595.80 |

**Observation :** La phrase grammaticalement incorrecte a une perplexité **42× plus élevée** (4595 vs 109).

**Explication :**

L'écart énorme s'explique par la distribution d'entraînement de GPT-2. Le modèle a appris les régularités syntaxiques de l'anglais : après "Artificial", il s'attend à voir "intelligence" (adj + nom), pas "fascinating" (adj + adj). La probabilité de `' fascinating'` après `'Artificial'` est seulement **1.8e-06**, contre **1.5e-01** pour `' intelligence'` dans la phrase correcte.

Le modèle est entraîné sur du texte bien formé où "Artificial intelligence" apparaît souvent, tandis que "Artificial fascinating" est extrêmement rare. La perplexité élevée reflète cette surprise : à chaque position, le modèle doit choisir parmi beaucoup plus de candidats car la séquence ne suit pas les patterns grammaticaux attendus. C'est la preuve que GPT-2 a bien internalisé les règles de grammaire anglaise, même sans supervision explicite.

### Question 4.d 
**Phrase française :** `"L'intelligence artificielle est fascinante."`

**Résultats :**
```
Perplexité: 383.04
```

**Comparaison :**
- Phrase anglaise correcte : 108.96
- Phrase française correcte : 383.04
- Phrase anglaise incorrecte : 4595.80

**Explication :**

La phrase française a une perplexité **3.5× plus élevée** que la phrase anglaise, mais reste bien **12× plus basse** que la phrase anglaise mal formée. Pourquoi ?

GPT-2 est principalement entraîné sur du texte anglais (la majorité du corpus WebText). Le français est présent mais minoritaire. Résultat : le modèle connaît moins bien les patterns du français et tokenise moins efficacement (10 tokens vs 6 en anglais pour des phrases similaires). Certains tokens sont très improbables : `' artific'` → **7.1e-06**, `' fasc'` → **3.4e-05**.

Cependant, la perplexité reste raisonnable (383 vs 4595) car la phrase est grammaticalement correcte et GPT-2 a vu du français pendant l'entraînement. Il capte la structure même s'il est moins confiant. C'est cohérent avec un modèle multilingue implicite mais biaisé vers l'anglais.

### Question 4.e 

**Préfixe** : `"Artificial intelligence is"`

**Top-10 tokens suivants** :
```
' a' 1.205e-01
' the' 5.254e-02
' not' 4.324e-02
' an' 3.092e-02
' now' 2.062e-02
' one' 1.890e-02
' also' 1.880e-02
' already' 1.716e-02
' becoming' 1.606e-02
' just' 1.422e-02
```

**Commentaire** :

Les prédictions sont très plausibles ! On voit :
- Des articles (`' a'`, `' the'`, `' an'`) qui permettent de continuer avec un nom
- Des adverbes de temps/manière (`' now'`, `' already'`, `' just'`)
- Des adjectifs/verbes (`' becoming'`)
- Une négation (`' not'`)
- Tous les tokens incluent l'espace initial (symbole `Ġ`), ce qui est logique après "is"

Le modèle a bien capté la structure grammaticale : après "is", on attend soit un adjectif, soit un article + nom, soit un adverbe. Pas de ponctuation dans le top-10, ce qui est cohérent (la phrase n'est pas terminée).

---

## Exercice 5 

**Prompt utilisé** : `"The future of artificial intelligence is"`

### Question 5.a 

**Seed** : 42

On fixe le seed pour rendre les résultats reproductibles. Sans seed, les méthodes de sampling (qui utilisent de l'aléatoire) donneraient des résultats différents à chaque exécution, rendant impossible la comparaison et le débogage.

### Question 5.b
**Sortie greedy (max_length=50)** :
```terminaloutput
The future of artificial intelligence is uncertain.

"We're not sure what the future will look like," said Dr. Michael S. Schoenfeld, a professor of computer science at the University of California, Berkeley. "But we're not
```

**Reproductibilité** : Relancé 3 fois → résultat **identique** à chaque fois.

Le greedy decoding est complètement déterministe : à chaque position, il choisit le token avec la probabilité maximale. Pas d'aléatoire = même input → même output, toujours.

### Question 5.c 

**Sortie 1 (seed=1)** :
```terminaloutput
The future of artificial intelligence is up in the air, and the future of artificial intelligence is now about to change. For now, we're just waiting for the technology to be perfected so that we can take it to the next level.
```

**Sortie 2 (seed=2)** :
```terminaloutput
The future of artificial intelligence is not clear, but that could change. The early progress of AI has been largely due to the ability to do some things fairly quickly, like calculate things, but the future is not clear. The early progress of AI has
```

**Comparaison avec greedy** :

Le sampling introduit beaucoup plus de **diversité** : chaque seed donne une sortie différente avec des thèmes variés (incertitude, attente, progrès). Le greedy produit toujours le même texte générique. Niveau cohérence, le sampling reste correct mais on voit quelques **répétitions** (seed 3 : "bright and bright", seed 4 : "very, very bright"). Le greedy est plus fluide mais aussi plus ennuyeux.

**Rôle des paramètres** :
- **Temperature (0.7)** : Contrôle l'aplatissement des probabilités. Plus haute = plus de diversité/créativité, plus basse = plus proche du greedy.
- **top_k (50)** : Ne considère que les 50 tokens les plus probables à chaque position. Évite les tokens complètement improbables.
- **top_p (0.95)** : Nucleus sampling - garde les tokens dont la somme des probas atteint 95%. Adaptatif : si un token est très probable, on en garde peu ; sinon, on en garde plus.

### Question 5.d 

**AVEC repetition_penalty=2.0 (seed=3)** :
```terminaloutput
The future of artificial intelligence is bright and exciting. We need a way to capture that information, but it has been very challenging for us," said James Pritchard from the University's Centre on Artificial Intelligence (CAI), who was not involved in
```

**SANS pénalité (seed=3)** :
```terminaloutput
The future of artificial intelligence is bright and bright. The future of the Internet of Things, and the future of the future of the Internet of Things industry.
```

**Observation** : La pénalité élimine complètement les répétitions ("bright and bright" → "bright and exciting", pas de répétition de "future of"). Le texte avec pénalité est plus varié et lisible. 
**Effet secondaire** : le texte devient parfois moins naturel (le modèle est forcé d'utiliser des mots moins probables pour éviter les répétitions).

### Question 5.e
**Temperature 0.1 (basse)** :
```terminaloutput
The future of artificial intelligence is uncertain. But the future of artificial intelligence is not. The future of artificial intelligence is not. The future of artificial intelligence is not. The
```

**Temperature 2.0 (haute)** :
```terminaloutput
The future of artificial intelligence is up in the air again in 2014 as Google unveils its new platform called MachineStory-AI called Watson from the Stanford Institute for Artificial Intelligence (SetBorg). For IBM and for everyone trying to get their heads in
```

**Compromis cohérence vs diversité** :

Avec **temp=0.1**, le modèle devient quasi-déterministe et tombe dans des boucles de répétition. C'est très cohérent grammaticalement mais complètement inutile (répète la même phrase).

Avec **temp=2.0**, c'est l'inverse : le texte est très créatif et diversifié, mais on voit des incohérences ("MachineStory-AI called Watson", "Stanford Institute" alors que Watson c'est IBM). Les tokens peu probables sont sélectionnés, ce qui crée des combinaisons bizarres.

Le sweet spot est entre 0.7-1.0 : assez de diversité pour être intéressant, assez de cohérence pour être lisible.

### Question 5.f : Beam search (num_beams=5)

**Sortie beam search** :
```terminaloutput
The future of artificial intelligence is in the hands of the next generation of scientists and engineers.

The future of artificial intelligence is in the hands of the next generation of scientists and engineers.

The future of artificial intelligence is in the hands of
```

**Comparaison** :

Le beam search cherche la séquence la plus **probable globalement** (pas juste token par token). Résultat : texte très **générique** et **répétitif** - la phrase "in the hands of the next generation" est ultra-probable mais ennuyeuse. C'est pire que le greedy en termes de répétitions. Le beam explore 5 chemins en parallèle mais converge vers le même pattern répétitif. Aucune diversité.

### Question 5.g

| num_beams | Temps | Sortie |
|-----------|-------|--------|
| 5 | 0.816s | (identique ci-dessus) |
| 10 | 0.903s | (identique) |
| 20 | 1.608s | (identique) |

**Observation** : Le temps augmente avec le nombre de beams (~2× plus lent pour 20 beams), mais la sortie reste identique !

**Explication** : La complexité du beam search est O(beams × vocab_size). Avec plus de beams, on explore plus de chemins en parallèle, donc plus de calculs. Mais ici, les 5 meilleurs chemins convergent tous vers la même solution répétitive, donc ajouter plus de beams ne change rien à la sortie finale. C'est juste plus lent sans bénéfice.
