from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class GPTConfig:
    """Hyperparamètres du GPT-2 Small (124M), ajustables pour les tests."""
    vocab_size: int = 50_257
    block_size: int = 1_024
    n_layer: int = 12
    n_head: int = 12
    n_embd: int = 768
    dropout: float = 0.1
    bias: bool = True

    def __post_init__(self):
        if min(self.vocab_size, self.block_size, self.n_layer, self.n_head, self.n_embd) <= 0:
            raise ValueError('Les dimensions doivent être strictement positives.')
        if self.n_embd % self.n_head:
            raise ValueError('n_embd doit être divisible par n_head.')
        if not 0.0 <= self.dropout < 1.0:
            raise ValueError('dropout doit être dans [0, 1).')

    def to_dict(self):
        return asdict(self)
