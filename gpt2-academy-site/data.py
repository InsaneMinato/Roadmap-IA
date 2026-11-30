from pathlib import Path
import argparse
import numpy as np
import torch
from torch.utils.data import Dataset


class TokenWindows(Dataset):
    """Fenêtres contiguës : x[t] sert à prédire le token suivant y[t]."""
    def __init__(self, path, block_size):
        self.tokens = np.load(path, mmap_mode='r')
        if self.tokens.ndim != 1 or self.tokens.dtype != np.uint16:
            raise ValueError('Le fichier attendu est un tableau 1D uint16.')
        if block_size < 1:
            raise ValueError('block_size doit être positif.')
        self.block_size = block_size

    def __len__(self):
        return max(0, len(self.tokens) - self.block_size)

    def __getitem__(self, i):
        if not 0 <= i < len(self):
            raise IndexError(i)
        # Copie vers int64 : memmap est en lecture seule et torch.long est
        # le type requis par nn.Embedding/CrossEntropyLoss.
        row = np.array(self.tokens[i:i + self.block_size + 1], dtype=np.int64)
        return torch.from_numpy(row[:-1]), torch.from_numpy(row[1:])


def encode_corpus(txt_path, out_path, validation_fraction=0.05):
    try:
        import tiktoken
    except ImportError as exc:
        raise RuntimeError('Installez tiktoken : python -m pip install tiktoken') from exc
    if not 0.0 <= validation_fraction < 1.0:
        raise ValueError('validation_fraction doit être dans [0,1).')
    enc = tiktoken.get_encoding('gpt2')
    text = Path(txt_path).read_text(encoding='utf-8')
    ids = enc.encode(text, allowed_special={'<|endoftext|>'})
    if len(ids) < 2:
        raise ValueError('Le corpus doit produire au moins deux tokens.')
    arr = np.asarray(ids, dtype=np.uint16)  # ID max=50 256 : uint16 suffit.
    split = int(len(arr) * (1 - validation_fraction))
    if validation_fraction and split < 2:
        raise ValueError('Corpus trop court pour le split demandé.')
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    np.save(out, arr[:split])
    if validation_fraction:
        np.save(out.with_name('val' + out.suffix), arr[split:])
    print(f'{len(arr):,} tokens; train={split:,}; validation={len(arr)-split:,}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Tokeniser un corpus avec le tokenizer GPT-2.')
    parser.add_argument('corpus', nargs='?', default='corpus.txt')
    parser.add_argument('--output', default='train.npy')
    parser.add_argument('--val-fraction', type=float, default=0.05)
    args = parser.parse_args()
    encode_corpus(args.corpus, args.output, args.val_fraction)
