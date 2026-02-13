import torch
import math
from transformers import GPT2LMHeadModel, GPT2Tokenizer

model = GPT2LMHeadModel.from_pretrained("gpt2")
tokenizer = GPT2Tokenizer.from_pretrained("gpt2")

# Test multiple phrases
phrases = [
    "Artificial intelligence is fascinating.",
    "Artificial fascinating intelligence is.",
    "L'intelligence artificielle est fascinante."
]

for phrase in phrases:
    print(f"\n{'='*60}")
    print(f"Phrase: {phrase}")
    print('='*60)

    inputs = tokenizer(phrase, return_tensors="pt")

    with torch.no_grad():
        outputs = model(**inputs)
        logits = outputs.logits

    # Probabilités
    probs = torch.softmax(logits, dim=-1)

    # Afficher P(token_t | tokens_) pour t>=1
    input_ids = inputs["input_ids"][0]
    print("\nProbabilités par token:")
    for t in range(1, len(input_ids)):
        tok_id = input_ids[t].item()
        p = probs[0, t-1, tok_id].item()
        tok_txt = tokenizer.decode([tok_id])
        print(f"  {t} {repr(tok_txt)} {p:.3e}")

    # Perplexité
    log_probs = torch.log_softmax(logits, dim=-1)

    total_logp = 0.0
    n = 0

    for t in range(1, len(input_ids)):
        tok_id = input_ids[t].item()
        lp = log_probs[0, t-1, tok_id].item()
        total_logp += lp
        n += 1

    avg_neg_logp = - total_logp / n
    ppl = math.exp(avg_neg_logp)

    print(f"\ntotal_logp: {total_logp}")
    print(f"avg_neg_logp: {avg_neg_logp}")
    print(f"perplexity: {ppl:.2f}")