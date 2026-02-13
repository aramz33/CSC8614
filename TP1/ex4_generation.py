import torch
from transformers import GPT2LMHeadModel, GPT2Tokenizer

SEED = 42  # TODO
torch.manual_seed(SEED)

model = GPT2LMHeadModel.from_pretrained("gpt2")
tokenizer = GPT2Tokenizer.from_pretrained("gpt2")

prompt = "The future of artificial intelligence is"
inputs = tokenizer(prompt, return_tensors="pt")


outputs = model.generate(
    **inputs,
    max_length=50,
)

text = tokenizer.decode(outputs[0], skip_special_tokens=True)
print(text)

def generate_once(seed):
    torch.manual_seed(seed)
    out = model.generate(
        **inputs,
        max_length=50,
        do_sample=True,
        temperature=0.7,
        top_k=50,
        top_p=0.95,
    )
    return tokenizer.decode(out[0], skip_special_tokens=True)

for s in [1, 2, 3, 4, 5]:
    print("SEED", s)
    print(generate_once(s))
    print("-" * 40)


out_beam = model.generate(
    **inputs,
    max_length=50,
    num_beams=5,
    early_stopping=True
)
txt_beam = tokenizer.decode(out_beam[0], skip_special_tokens=True)
print(txt_beam)

# 5.d : Avec pénalité de répétition
print("5.d : w/ répétition penalty")
torch.manual_seed(3)  # Seed 3 avait des répétitions
out_penalty = model.generate(
    **inputs,
    max_length=50,
    do_sample=True,
    temperature=0.7,
    top_k=50,
    top_p=0.95,
    repetition_penalty=2.0,
)
print(tokenizer.decode(out_penalty[0], skip_special_tokens=True))

# 5.e : Températures extrêmes
print("5.e : Températures extrêmes")
torch.manual_seed(1)
out_low = model.generate(
    **inputs,
    max_length=50,
    do_sample=True,
    temperature=0.1,
    top_k=50,
    top_p=0.95,
)
print(tokenizer.decode(out_low[0], skip_special_tokens=True))

torch.manual_seed(1)
out_high = model.generate(
    **inputs,
    max_length=50,
    do_sample=True,
    temperature=2.0,
    top_k=50,
    top_p=0.95,
)
print(tokenizer.decode(out_high[0], skip_special_tokens=True))

# 5.g : Beam search avec différents nombres de beams
print("5.g : Beam search - comparaison temps")
import time

for num_beams in [5, 10, 20]:
    start = time.time()
    out = model.generate(
        **inputs,
        max_length=50,
        num_beams=num_beams,
        early_stopping=True
    )
    elapsed = time.time() - start
    txt = tokenizer.decode(out[0], skip_special_tokens=True)
    print(f"\nnum_beams={num_beams} | temps={elapsed:.3f}s")
    print(txt)
