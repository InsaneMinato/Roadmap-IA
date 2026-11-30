import argparse
import math
import random
import time
import numpy as np
import torch
from torch.utils.data import DataLoader
from config import GPTConfig
from model import GPT
from data import TokenWindows


def main():
    parser = argparse.ArgumentParser(description='Entraînement de GPT-2 à partir de tokens .npy')
    parser.add_argument('--train', default='train.npy')
    parser.add_argument('--val', default='val.npy')
    parser.add_argument('--steps', type=int, default=10_000)
    parser.add_argument('--batch', type=int, default=4)
    parser.add_argument('--accum', type=int, default=4)
    parser.add_argument('--lr', type=float, default=3e-4)
    parser.add_argument('--block-size', type=int, default=1024)
    parser.add_argument('--checkpoint', default='checkpoint.pt')
    args = parser.parse_args()
    if min(args.steps, args.batch, args.accum, args.block_size) <= 0:
        parser.error('steps, batch, accum et block-size doivent être positifs')
    seed = 1337
    random.seed(seed); np.random.seed(seed); torch.manual_seed(seed)
    device = 'cuda' if torch.cuda.is_available() else 'cpu'
    cfg = GPTConfig(block_size=args.block_size)
    train_ds = TokenWindows(args.train, cfg.block_size)
    if len(train_ds) < args.batch:
        raise RuntimeError(f'Corpus trop court: {len(train_ds)} fenêtres pour batch={args.batch}.')
    loader = DataLoader(train_ds, batch_size=args.batch, shuffle=True,
                        drop_last=True, pin_memory=device == 'cuda')
    val_ds = TokenWindows(args.val, cfg.block_size) if args.val else None
    if val_ds is not None and len(val_ds) == 0:
        val_ds = None
    model = GPT(cfg).to(device)
    # Decay sur matrices de poids, pas sur biais ni gain/biais LayerNorm.
    decay, no_decay = [], []
    for name, param in model.named_parameters():
        if param.ndim >= 2 and name.endswith('weight'):
            decay.append(param)
        else:
            no_decay.append(param)
    optimizer = torch.optim.AdamW([
        {'params': decay, 'weight_decay': 0.1},
        {'params': no_decay, 'weight_decay': 0.0}],
        lr=args.lr, betas=(0.9, 0.95))
    use_cuda = device == 'cuda'
    use_bf16 = use_cuda and torch.cuda.is_bf16_supported()
    amp_dtype = torch.bfloat16 if use_bf16 else torch.float16
    scaler = torch.amp.GradScaler('cuda', enabled=use_cuda and not use_bf16)

    def lr_at(step):
        warmup = min(200, max(1, args.steps // 10))
        if step < warmup:
            return args.lr * (step + 1) / warmup
        p = min(1.0, (step - warmup) / max(1, args.steps - warmup))
        return args.lr * 0.1 + 0.5 * args.lr * 0.9 * (1 + math.cos(math.pi * p))

    model.train(); step = 0; iterator = iter(loader); started = time.time()
    while step < args.steps:
        optimizer.zero_grad(set_to_none=True)
        total_loss = 0.0
        for _ in range(args.accum):
            try:
                xb, yb = next(iterator)
            except StopIteration:
                iterator = iter(loader); xb, yb = next(iterator)
            xb = xb.to(device, non_blocking=use_cuda)
            yb = yb.to(device, non_blocking=use_cuda)
            with torch.autocast(device_type='cuda', dtype=amp_dtype, enabled=use_cuda):
                _, loss = model(xb, yb)
                scaled_loss = loss / args.accum
            scaler.scale(scaled_loss).backward()
            total_loss += loss.detach().item() / args.accum
        scaler.unscale_(optimizer)
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        for group in optimizer.param_groups:
            group['lr'] = lr_at(step)
        scaler.step(optimizer); scaler.update(); step += 1
        if step % 100 == 0 or step == 1:
            tok_s = step * args.batch * args.accum * cfg.block_size / max(time.time()-started, 1e-9)
            print(f'etape {step}/{args.steps} train_loss={total_loss:.4f} tokens/s={tok_s:.0f}')
        if step % 1000 == 0 or step == args.steps:
            val_loss = None
            if val_ds is not None:
                model.eval()
                with torch.no_grad():
                    vx, vy = val_ds[0]
                    _, vl = model(vx[None].to(device), vy[None].to(device))
                    val_loss = vl.item()
                model.train()
            torch.save({'model': model.state_dict(), 'config': cfg.to_dict(),
                        'step': step, 'optimizer': optimizer.state_dict()}, args.checkpoint)
            if val_loss is not None:
                print(f'validation_loss={val_loss:.4f}')
    print(f'Entraînement terminé; checkpoint: {args.checkpoint}')


if __name__ == '__main__':
    main()
