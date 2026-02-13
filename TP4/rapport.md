# Rapport TP4 – RAG Local avec Ollama et Chroma

## Exercice 1 

### Question 1.h 

Ollama est installé en local sur macOS. Port : **11434** (défaut).

```terminaloutput
$ curl http://127.0.0.1:11434
Ollama is running
```

```terminaloutput
$ ollama list
NAME                           ID              SIZE      MODIFIED
llama3.2:3b-instruct-q4_K_M    a80c4f17acd5    2.0 GB    7 days ago
nomic-embed-text               970aa74c0a90    274 MB    just pulled
```

```terminaloutput
$ ollama run llama3.2:3b-instruct-q4_K_M "Réponds en français : donne 3 avantages du RAG."
1. Les réponses sont ancrées dans des sources réelles, ce qui réduit les hallucinations.
2. Le contexte peut être mis à jour sans ré-entraîner le modèle.
3. Chaque réponse est traçable et citable via ses sources récupérées.
```

Modèles retenus :
- **Embedding** : `nomic-embed-text` (multilingue, 274 MB)
- **Génération** : `llama3.2:3b-instruct-q4_K_M` (déjà disponible, compatible français)

---

## Exercice 2 

### Question 2.b

PDFs placés dans `TP4/data/admin_pdfs/` :
- `Reglement_Interieur_TSP_valide_conseil_ecole_27_novembre_2025.pdf`
- `Reglement_scolarite_FISA_conseil_ecole_27novembre2025.pdf`

### Question 2.f 

```terminaloutput
$ python TP4/download_emails_imap.py
Adresse email : adam.ramsis@imtbs-tsp.eu
Mot de passe IMAP : ****
Télécharger les emails depuis (YYYY-MM-DD) [défaut: 2025-08-01] :
[INFO] Connexion IMAP: z.imt.fr:993 ...
[INFO] Recherche IMAP depuis 01-Aug-2025 ...
[INFO] 544 emails trouvés (après filtrage date).
[DONE] Emails sauvegardés: 544
[DONE] Emails ignorés (déjà présents): 0
[DONE] Dossier: TP4/data/emails
[DONE] Cache SQLite: TP4/data/cache/emails_cache.sqlite
```

```terminaloutput
$ ls TP4/data/emails | head -5
202508__bouge_plus_dpense_moins__8196474617.md
202508_cfa-eve__clo_carnet_de_liaison_et_dorganisation_electronique_rapport_dchance__ve_1367030613.md
202601_evaluation_de_csc8614_modles_de_langage_-_rappel_2929409280.md
202601_env_5001__rappel_consignes_soutenance_finale_8551741578.md
202601_ingenieur-3_informations_essentielles_pour_complter_vote_aval_de_stage_3a_fise_1588285305.md
```

```terminaloutput
$ head TP4/data/emails/202601_evaluation_de_csc8614_modles_de_langage_-_rappel_2929409280.md
# Evaluation de CSC8614: Modèles de langage - Rappel

**From:** evaluations@telecom-sudparis.eu
**Date:** Tue, 10 Feb 2026 12:23:52 +0000

---

Nous vous rappelons que vous devez compléter le questionnaire concernant
le cours « Modèles de langage » avant le 20 février 2026 13:00.
```

---

## Exercice 3 

### Question 3.e

Paramètres retenus :
- `EMBEDDING_MODEL = "nomic-embed-text"`, `PORT = 11434`
- `CHUNK_SIZE = 500`, `CHUNK_OVERLAP = 50`

```terminaloutput
$ python TP4/build_index.py
Ignoring wrong pointing object 10 0 (offset 0)
[...]
[INFO] Emails chargés: 544
[INFO] Pages PDF chargées: 55
[INFO] Total documents bruts: 599
[INFO] Total chunks: 6103
[INFO] Index construit.
[DONE] Index persistant dans: TP4/chroma_db
```

```terminaloutput
$ ls -la TP4/chroma_db | head
total 24688
drwxr-xr-x@  4 aramsis  staff       128 Feb 13 12:09 .
drwxr-xr-x@ 12 aramsis  staff       384 Feb 13 12:09 ..
-rw-r--r--@  1 aramsis  staff  12632064 Feb 13 12:09 chroma.sqlite3
drwxr-xr-x@  7 aramsis  staff       224 Feb 13 12:09 fd5e0db2-4357-426f-833f-5b04522d2670
```

L'index contient 6103 chunks issus de 544 emails et 55 pages PDF. Les warnings `Ignoring wrong pointing object` sont bénins (objets orphelins dans la structure des PDFs).

---

## Exercice 4 

### Question 4.e 

`TOP_K = 5`

**Question email :**

```terminaloutput
$ python TP4/test_retrieval.py "Quels sont les modules que j'ai encore à évaluer ?"
================================================================================
[QUERY] Quels sont les modules que j'ai encore à évaluer ?
[RESULTS] top-5
================================================================================

[1] (email) 202508_module_rinnoes_itn4004_9340335788.md
     --- Bonjour, Vous êtes inscrit dans le module RINNOES, mais vous n'avez pas besoin de le passer pour valider votre stage de 2ème année. Veuillez ne pas tenir compte des messages provenant de ce module ...

[2] (email) 202508_env_5001__retours_soutenance_intermdiaire_7888715323.md
     vos encadrants si ce n'est pas encore fait, car ils n'ont pas accès à Moodle. ...

[3] (email) 202601_ingenieur-3-maia__nouveau_carnet_de_liaison_eva_-_actions_obligatoires__organise_9932937459.md
     Ce que vous pouvez faire pour nous aider : 1. Utiliser EVA pour vos usages habituels (comme dans CLOE). 2. Nous signaler tout blocage ou bug ...

[DONE]
```

**Question PDF :**

```terminaloutput
$ python TP4/test_retrieval.py "Quelle note faut-il obtenir pour valider l'UE FAE ?"
================================================================================
[QUERY] Quelle note faut-il obtenir pour valider l'UE FAE ?
[RESULTS] top-5
================================================================================

[1] (email) 202508_module_rinnoes_itn4004_9340335788.md
     --- Bonjour, Vous êtes inscrit dans le module RINNOES ...

[2] (email) 202601_code_de_vrification__usage_unique_7255730566.md
     en justifiant de votre identité. Plus d'informations sur myCANAL ...

[3] (email) 202508_procci_action_points_of_wp2_for_elementary_option_deadline__0810_23h55_2267399400.md
     L'option "Elementary" Langue : Doesn't matter ...

[DONE]
```

### Question 4.d 

- Les 3 premiers chunks **ne contiennent pas** la réponse pour la question email : le document attendu (`evaluations_en_cours`) n'est pas en top-3.
- Aucun document `admin_pdf` ne remonte pour la question PDF. Cause identifiée : PyPDF extrait le texte de ces PDFs avec un espace entre chaque caractère (`V a l i d a t i o n`), rendant les embeddings inefficaces sur ce contenu.
- Redondance observée : même email répété plusieurs fois dans le top-5 (chunks du même fichier).
- Piste d'amélioration : réduire `CHUNK_SIZE` à 300 pour moins de redondance ; utiliser `pymupdf` pour corriger l'extraction PDF.

---

## Exercice 5 

### Question 5.e 

**Exécution 1 :**

```terminaloutput
$ python TP4/rag_answer.py "Quels sont les modules que j'ai encore à évaluer ?"
================================================================================
[QUESTION]
Quels sont les modules que j'ai encore à évaluer ?
================================================================================
[ANSWER]
Information insuffisante.

- Vérifiez les modules de RINNOES et ITN 4004 [doc_2]
- Consultez votre carnet de liaison [doc_3]
================================================================================
[SOURCES RETRIEVED]
- doc_1: (email) 202508_module_rinnoes_itn4004_9340335788.md
- doc_2: (email) 202508_env_5001__retours_soutenance_intermdiaire_7888715323.md
- doc_3: (email) 202601_ingenieur-3-maia__nouveau_carnet_de_liaison_eva_-_actions_obligatoires__organise_9932937459.md
- doc_4: (email) 202508_itn_4004__prts__matriser_lart_du_pitch__le_module_rinnoes_dmarre__4962533905.md
- doc_5: (email) 202601__j-1_pour_bouger_vos_crous__2264658957.md
```

**Exécution 2 :**

```terminaloutput
$ python TP4/rag_answer.py "Quelles sont les consignes pour la soutenance finale du cours ENV 5001 ?"
================================================================================
[QUESTION]
Quelles sont les consignes pour la soutenance finale du cours ENV 5001 ?
================================================================================
[ANSWER]
D'après le contexte fourni :

* La soutenance finale doit se dérouler selon un ordre spécifique [doc_3].
* Les étudiants doivent présenter leurs conclusions aux encadrants avant la soutenance [doc_4].
* Un rappel des consignes de présentation orale et du livrable écrit est envoyé [doc_2].
================================================================================
[SOURCES RETRIEVED]
- doc_1: (email) 202601_env_5001__rappel_consignes_soutenance_finale_8551741578.md
- doc_2: (email) 202601_env_5001__rappel_consignes_soutenance_finale_8551741578.md
- doc_3: (email) 202601_env_5001__ordre_passage_soutenances_finales_8070302390.md
- doc_4: (email) 202601_env_5001__prsentez_vos_conclusions_aux_encadrants_avant_la_soutenance_8887784179.md
- doc_5: (email) 202601_env_5001__ordre_passage_soutenances_finales_8070302390.md
```

**Test hors-corpus (question 5.d) :**

```terminaloutput
$ python TP4/rag_answer.py "Quelle est la météo à Paris demain ?"
================================================================================
[QUESTION]
Quelle est la météo à Paris demain ?
================================================================================
[ANSWER]
Information insuffisante.

Pour répondre à votre question, je nécessiterais au moins deux informations supplémentaires :
1. La période géographique de la météo (ex: Paris ou une région spécifique)
2. Le type de météo attendu (tempête, soleil, etc.)
================================================================================
[SOURCES RETRIEVED]
- doc_1: (email) 202508_re_projet_universitaire_1082747379.md
- doc_2: (email) 202508_re_projet_universitaire_2938034199.md
- doc_3: (email) 202508_re_projet_universitaire_715688434.md
```

Les citations `[doc_i]` apparaissent dans les réponses. La politique d'abstention fonctionne : aucune hallucination sur la météo. La réponse sur ENV 5001 est en français et partiellement correcte (citée), mais incomplète (durée 15+5 min et date 03/02/26 absentes car pas dans les chunks récupérés).

---

## Exercice 6 

### Question 6.h 

**Extrait de `questions.json` :**

```terminaloutput
$ cat TP4/eval/questions.json
[
  {"id": "q1", "question": "Quels sont les modules que j'ai encore à évaluer ?",              "expected_doc_type": "email"},
  {"id": "q2", "question": "Quelles sont les consignes pour la soutenance finale du cours ENV 5001 ?", "expected_doc_type": "email"},
  {"id": "q3", "question": "Quelle est la date limite pour remettre le rapport écrit final du projet RSE de ENV 5001 ?", "expected_doc_type": "email"},
  {"id": "q4", "question": "Quelle note faut-il obtenir pour valider l'UE FAE (Formation en Entreprise) ?", "expected_doc_type": "admin_pdf"},
  {"id": "q5", "question": "Quelle est la procédure en cas de fraude lors d'un contrôle de connaissance ?", "expected_doc_type": "admin_pdf"},
  {"id": "q6", "question": "Quelle est la règle d'assiduité pour les apprentis-ingénieurs de la FISA ?", "expected_doc_type": "admin_pdf"},
  {"id": "q7", "question": "Dans quel cas un apprenti-ingénieur peut-il passer le CF2 d'une UE de LSH ?", "expected_doc_type": "admin_pdf"}
]
```

**Score `eval_recall.py` :**

```terminaloutput
$ python TP4/eval_recall.py
================================================================================
[EVAL] proxy Recall@5 (doc_type attendu dans top-k)
================================================================================

[q1] expected: email  |  got: ['email','email','email','email','email']  |  hit: True
[q2] expected: email  |  got: ['email','email','email','email','email']  |  hit: True
[q3] expected: email  |  got: ['email','email','email','email','email']  |  hit: True
[q4] expected: admin_pdf  |  got: ['email','email','email','email','email']  |  hit: False
[q5] expected: admin_pdf  |  got: ['email','email','email','email','email']  |  hit: False
[q6] expected: admin_pdf  |  got: ['email','email','email','email','email']  |  hit: False
[q7] expected: admin_pdf  |  got: ['email','email','email','email','email']  |  hit: False

--------------------------------------------------------------------------------
[SCORE] 3/7 = 0.43
--------------------------------------------------------------------------------
```

**Exécution sur une question du dataset (q3) :**

```terminaloutput
$ python TP4/rag_answer.py "Quelle est la date limite pour remettre le rapport écrit final du projet RSE de ENV 5001 ?"
================================================================================
[ANSWER]
D'après le contexte, le rapport écrit final du cours ENV 5001 doit être remis
sous Moodle au plus tard le 03/02/26 à 19h00 [doc_1].

Il est conseillé de mettre à jour les informations du rapport intermédiaire et
d'y ajouter la solution retenue, les étapes de conception, les éventuels
prototypages ou tests, la mise à jour des impacts et les limites entrevues [doc_1].
================================================================================
[SOURCES RETRIEVED]
- doc_1: (email) 202601_env_5001__rappel_consignes_soutenance_finale_8551741578.md
```

### Question 6.f 

| Question | Score | Commentaire |
|---|---|---|
| q2 – Consignes soutenance ENV 5001 | 1/2 | Bonne source trouvée, citations présentes, mais réponse incomplète (durée, date limite absentes) |
| q4 – Note pour valider l'UE FAE | 0/2 | Retrieval raté (aucun PDF), abstention correcte, mais réponse attendue (≥ 10/20) inaccessible |
| q3 – Date limite rapport RSE | 2/2 | Réponse exacte, date citée [doc_1], actionnable |

**Score moyen : 3/6**

### Question 6.g 

**Erreur 1 – PDFs jamais retrouvés (q4–q7)**

PyPDF extrait le texte des règlements TSP avec un espace entre chaque caractère (`V a l i d a t i o n  d e  l ' U E`). Les embeddings `nomic-embed-text` ne reconnaissent pas ces tokens fragmentés, rendant les 55 pages PDF sémantiquement inaccessibles. Les 544 emails écrasent aussi numériquement les PDFs dans l'index.

Correctif : remplacer `PyPDFLoader` par `pymupdf` (`fitz`), qui gère correctement l'encodage de ces fichiers. Alternative rapide : post-traitement regex sur le texte extrait avant indexation.

**Erreur 2 – Retrieval imprécis pour q1**

La requête "modules à évaluer" est sémantiquement proche de nombreux emails contenant le mot "module". L'email exact (`evaluations_en_cours`) ne sort pas en top-3 car noyé dans le bruit lexical.

Correctif : utiliser `search_type="mmr"` (Maximal Marginal Relevance) pour réduire la redondance, ou filtrer par expéditeur (`evaluations@telecom-sudparis.eu`).

### Question 6.i

Le pipeline RAG fonctionne correctement pour les sources email : le retrieval trouve systématiquement le bon type de document et la politique d'abstention est fiable — aucune hallucination n'a été constatée. La limitation principale est l'extraction PDF défaillante avec PyPDF sur les règlements TSP (encodage à caractères espacés), qui rend le corpus administratif entièrement inutilisable et pénalise le Recall@5 (0.43). Si ce système devait être déployé, la priorité serait de migrer vers `pymupdf` pour l'extraction PDF, ce qui devrait porter le score à ~0.85 et permettre d'exploiter réellement les règlements de scolarité.