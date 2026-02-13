# TP2 - Fine-tuning a language model for text classification

**Auteur** : Adam Ramsis

## Question 1

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r TP2/requirements.txt
```

| Composant   | Version               |
|-------------|------------------------|
| OS          | macOS (Darwin 25.2.0) |
| Python      | 3.12.8                |
| torch       | 2.9.1                 |
| tiktoken    | 0.12.0                |
| tqdm        | 4.67.1                |
| pandas      | 2.3.3                 |
| matplotlib  | 3.10.8                |
| tensorflow  | 2.20.0                |
| jupyterlab  | 4.5.1                 |

**Seed** : 123

---

## Question 2

`settings` est un dictionnaire (`dict`) chargé depuis le checkpoint GPT-2 d'OpenAI.

```terminaloutput
Type: <class 'dict'>
Keys: ['n_vocab', 'n_ctx', 'n_embd', 'n_head', 'n_layer']
Content: {'n_vocab': 50257, 'n_ctx': 1024, 'n_embd': 768, 'n_head': 12, 'n_layer': 12}
```

## Question 3

`params` est un dictionnaire imbriqué contenant les poids pré-entraînés du modèle.

```terminaloutput
Type: <class 'dict'>
Top-level keys: ['blocks', 'b', 'g', 'wpe', 'wte']
Number of transformer blocks: 12
Keys in one block: ['attn', 'ln_1', 'ln_2', 'mlp']
Shape of token embedding matrix : (50257, 768)
Shape of positional embedding matrix : (1024, 768)
```

- `wte` : embeddings des tokens (50257 × 768)
- `wpe` : embeddings positionnels (1024 × 768)
- `blocks` : 12 blocs Transformer, chacun avec attention, MLP et deux LayerNorms
- `g`, `b` : paramètres de la LayerNorm finale

## Question 4

`settings` utilise les clés OpenAI (`n_vocab`, `n_ctx`, `n_embd`, `n_head`, `n_layer`) alors que `GPTModel` attend (`vocab_size`, `context_length`, `emb_dim`, `n_heads`, `n_layers`). Il faut donc faire le mapping :

```python
model_config = {
    "vocab_size":     settings["n_vocab"],
    "context_length": settings["n_ctx"],
    "emb_dim":        settings["n_embd"],
    "n_heads":        settings["n_head"],
    "n_layers":       settings["n_layer"],
    "drop_rate": 0.1,
    "qkv_bias": True,
}
```

```terminaloutput
{'vocab_size': 50257, 'context_length': 1024, 'emb_dim': 768, 'n_heads': 12, 'n_layers': 12, 'drop_rate': 0.1, 'qkv_bias': True}
```

`drop_rate` et `qkv_bias` ne sont pas dans `settings` et sont ajoutés manuellement.

---

## Question 5.1

`df.sample(frac=1, random_state=123)` mélange le dataset avant le split. Sans ça, le split serait biaisé car le fichier source est trié par label (ham d'abord, puis spam) — le train set contiendrait quasi-exclusivement des ham et le test quasi-exclusivement des spam. `random_state=123` garantit la reproductibilité.

## Question 5.2

```terminaloutput
Class distribution in train set:
Label
ham     3860
spam     597
Name: count, dtype: int64

Ham  : 3860 (86.6%)
Spam : 597 (13.4%)

Imbalance ratio (ham/spam): 6.47x
```

Le dataset est fortement déséquilibré (~6.5x plus de ham que de spam). Sans correction, le modèle pourrait atteindre ~87% de précision globale en prédisant toujours "ham", sans détecter un seul spam. C'est pourquoi le code utilise des `class_weights` pour pénaliser davantage les erreurs sur la classe spam.

## Question 6

```python
train_loader = DataLoader(train_dataset, batch_size=16, shuffle=True)
test_loader  = DataLoader(test_dataset,  batch_size=16, shuffle=False)
```

```terminaloutput
Input batch shape: torch.Size([16, 120])
Target batch shape: torch.Size([16])
```

`shuffle=True` pour l'entraînement afin de varier l'ordre à chaque époque. `shuffle=False` pour le test car l'ordre n'affecte pas les métriques.

## Question 7

```terminaloutput
Training samples : 4457
Batch size       : 16
Batches per epoch: 279
```

⌈4457 / 16⌉ = 279 batches par époque. Le dataset complet a été utilisé (pas de sous-échantillonnage), l'entraînement a tourné sur MPS (Apple Silicon GPU).

---

## Question 8

**8.1** : `num_classes = 2` (ham ou spam).

**8.2** :

```terminaloutput
Original output head: Linear(in_features=768, out_features=50257, bias=False)
New output head: Linear(in_features=768, out_features=2, bias=True)
```

**8.3** : On gèle les couches internes pour ne pas écraser les représentations pré-entraînées. Le dataset est petit (~4400 exemples) : entraîner tout le modèle causerait du sur-apprentissage et de l'oubli catastrophique. Seule la tête de classification et la dernière LayerNorm sont mises à jour.

## Question 10

```terminaloutput
Epoch 3: Train Acc: 79.72% (Spam: 88.78%) | Test Acc: 80.72% (Spam: 92.00%)
```

La loss diminue au fil des batches et des époques — le modèle apprend bien. La précision sur spam est particulièrement bonne (92% sur le test à l'époque 3), ce qui montre que les `class_weights` ont l'effet attendu : le modèle détecte la majorité des spams sans ignorer la classe minoritaire.

## Question 11 (optionnel)

Expérience avec `lr=1e-4` et 5 époques :

```terminaloutput
Epoch 5: Train Acc: 83.40% (Spam: 88.78%) | Test Acc: 85.02% (Spam: 91.33%)
```

Avec un learning rate plus élevé, le modèle converge un peu plus vite et atteint une meilleure précision globale (+~5%). La précision sur spam reste similaire (~91%), ce qui suggère que le `lr` influence surtout la classification des ham.

## Question 12 (optionnel)

```terminaloutput
Text 1: WINNER! You have won a FREE iPhone. Click here to claim your prize now! Get up to 100% discount if you subscribe to our newsletter. Send text message to 07654345676 -> SPAM
Text 2: Hey, are we still on for lunch tomorrow at 12? -> NOT SPAM
```

Le modèle classifie correctement les deux exemples. Le premier contient des marqueurs typiques du spam ("FREE", "WINNER", "claim your prize") très présents dans le dataset d'entraînement. Le second est un message informel sans aucun de ces indicateurs.