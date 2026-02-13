from transformers import GPT2Tokenizer

tokenizer = GPT2Tokenizer.from_pretrained("gpt2")
phrase = "Artificial intelligence is metamorphosing the world!"

# TODO: tokeniser la phrase
tokens = tokenizer.tokenize(phrase)

print(tokens)

# TODO: obtenir les IDs
token_ids = tokenizer.encode(phrase)
print("Token IDs:", token_ids)

print("Détails par token:")
for tid in token_ids:
    # TODO: décoder un seul token id
    txt = tokenizer.decode([tid])
    print(tid, repr(txt))

phrase2 = "GPT models use BPE tokenization to process unusual words like antidisestablishmentarianism."

tokens2 = tokenizer.tokenize(phrase2)
print(tokens2)

# TODO: extraire uniquement les tokens correspondant au mot long (optionnel mais recommandé)
# TODO: compter le nombre de sous-tokens

mot_long = "antidisestablishmentarianism"
tokens_mot_long = tokenizer.tokenize(mot_long)
print(f"\nTokens pour '{mot_long}':")
print(tokens_mot_long)
print(f"Nombre de sous-tokens: {len(tokens_mot_long)}")
