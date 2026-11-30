import argparse
import torch
from config import GPTConfig
from model import GPT


def generate(model, ids, max_new_tokens, temperature=1.0, top_k=None):
    if temperature <= 0:
        raise ValueError('temperature doit être strictement positive')
    model.eval()
    with torch.no_grad():
        for _ in range(max_new_tokens):
            context = ids[:, -model.cfg.block_size:]
            logits, _ = model(context)
            logits = logits[:, -1, :] / temperature
            if top_k is not None:
                k = min(max(1, top_k), logits.size(-1))
                threshold = torch.topk(logits, k, dim=-1).values[:, -1:]
                logits = logits.masked_fill(logits < threshold, float('-inf'))
            next_id = torch.multinomial(torch.softmax(logits, dim=-1), num_samples=1)
            ids = torch.cat((ids, next_id), dim=1)
    return ids


def main():
    parser = argparse.ArgumentParser(description='Générer du texte depuis checkpoint.pt')
    parser.add_argument('prompt', nargs='?', default='Dans un laboratoire')
    parser.add_argument('--checkpoint', default='checkpoint.pt')
    parser.add_argument('--tokens', type=int, default=120)
    parser.add_argument('--temperature', type=float, default=0.8)
    parser.add_argument('--top-k', type=int, default=40)
    args = parser.parse_args()
    try:
        import tiktoken
    except ImportError as exc:
        raise RuntimeError('Installez tiktoken : python -m pip install tiktoken') from exc
    device = 'cuda' if torch.cuda.is_available() else 'cpu'
    ckpt = torch.load(args.checkpoint, map_location=device, weights_only=False)
    cfg = GPTConfig(**ckpt['config'])
    model = GPT(cfg).to(device); model.load_state_dict(ckpt['model'])
    enc = tiktoken.get_encoding('gpt2')
    ids = torch.tensor([enc.encode(args.prompt)], device=device, dtype=torch.long)
    output = generate(model, ids, args.tokens, args.temperature, args.top_k)
    print(enc.decode(output[0].tolist()))


if __name__ == '__main__':
    main()
