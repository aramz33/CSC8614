# TP3 – Parameter-Efficient Fine-Tuning with LoRA

**Seed :** 200
**Python :** 3.12.8
**OS :** macOS Darwin 25.2.0
**Librairies :**
- torch 2.9.1
- tiktoken 0.12.0
- tensorflow 2.20.0
- pandas 2.3.3
- tqdm 4.67.1
- jupyterlab 4.5.1

---

## Question 1

Oui, il y a une différence visible. Avant LoRA, toutes les couches linéaires sont des `nn.Linear` standard. 
Après l'injection, elles sont remplacées par des `LinearWithLoRA` qui encapsulent chacune le `Linear` original et un `LoRALayer`. 
On voit bien la structure dans l'affichage du premier bloc :

```terminaloutput
Original Model Structure (Truncated):
TransformerBlock(
  (att): MultiHeadAttention(
    (W_query): Linear(in_features=768, out_features=768, bias=True)
    (W_key): Linear(in_features=768, out_features=768, bias=True)
    (W_value): Linear(in_features=768, out_features=768, bias=True)
    (out_proj): Linear(in_features=768, out_features=768, bias=True)
    (dropout): Dropout(p=0.1, inplace=False)
  )
  (ff): FeedForward(
    (layers): Sequential(
      (0): Linear(in_features=768, out_features=3072, bias=True)
      (1): GELU()
      (2): Linear(in_features=3072, out_features=768, bias=True)
    )
  )
  ...
)

Model Structure After LoRA (Truncated):
TransformerBlock(
  (att): MultiHeadAttention(
    (W_query): LinearWithLoRA(
      (linear): Linear(in_features=768, out_features=768, bias=True)
      (lora): LoRALayer()
    )
    (W_key): LinearWithLoRA(
      (linear): Linear(in_features=768, out_features=768, bias=True)
      (lora): LoRALayer()
    )
    ...
  )
  ...
)
```

La couche `LinearWithLoRA` définie dans l'exercice 2 est bien présente partout sauf sur `out_head`.

## Question 2

Après gel des poids et activation de LoRA uniquement :

```terminaloutput
trainable params: 1,327,104 || all params: 164,364,288 || trainable%: 0.81%
```

Seulement 0.81% des paramètres sont entraînables. Ce sont uniquement les matrices A et B de faible rang (rank=8) dans chaque `LoRALayer`.

## Question 3

Après remplacement de `out_head` par une tête de classification à 2 classes et réactivation des paramètres LoRA + nouvelle tête :

```terminaloutput
trainable params: 1,328,642 || all params: 125,768,450 || trainable%: 1.06%
```

Deux différences par rapport à l'étape précédente :

1. **`all_params` a diminué** (~164M → ~125M) : on a remplacé `out_head` qui projetait vers le vocabulaire (768 × 50257 ≈ 38.6M paramètres) par une couche linéaire à 2 classes (768 × 2 + 2 = 1538 paramètres). Cela retire environ 38.6M paramètres du total.

2. **`trainable_params` a légèrement augmenté** (+1538) : la nouvelle tête de classification est entraînable, ses paramètres s'ajoutent aux matrices LoRA.

La fraction entraînable passe de 0.81% à 1.06%, ce qui reste très faible.

## Question 4

Seul le résumé de l'époque est disponible :

```terminaloutput
Epoch 1 Finished | Avg Loss: 0.4181 | Acc: 90.18% | Time: 411.51s
```

La loss diminue au fil des batches. Une accuracy de 90% sur le train après une seule époque est raisonnable pour une tâche de classification binaire sur un dataset équilibré. Le fait que le modèle apprenne correctement avec si peu de paramètres entraînables confirme l'intérêt de LoRA.

## Question 5

```terminaloutput
Test Set Accuracy: 97.32%
```

La précision sur le test set (97.32%) est supérieure à celle du train set (90.18%). Cela peut paraître surprenant mais s'explique en partie par la petite taille du test set (299 exemples), ce qui introduit de la variance. Il n'y a pas de signe d'overfitting : le modèle généralise bien, ce qui est cohérent avec le fait que la majorité des poids sont gelés et que seule une petite fraction est adaptée.

Test de classification sur deux exemples :

```terminaloutput
Text: 'There is a big cash prize for you, call immediately.'
Prediction: HAM (Normal) (Confidence: 0.95)
------------------------------
Text: 'Hey, are we still meeting for lunch tomorrow?'
Prediction: HAM (Normal) (Confidence: 1.00)
------------------------------
```
