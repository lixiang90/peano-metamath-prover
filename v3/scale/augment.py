"""Exact premise permutation and first-use variable renaming on batched padded inputs."""

import torch


class Reshuffle:
    def __init__(self, symbols, device):
        self.tokens = torch.tensor(
            [symbols[f"v{i}"] for i in range(32)] + [0], device=device
        )
        self.old = torch.full((max(symbols.values()) + 1,), 32, device=device)
        self.old[self.tokens[:-1]] = torch.arange(32, device=device)
        self.roles = torch.arange(10, device=device)

    def __call__(self, x, programs, draws=None):
        # Role 0 is the library, 1 is the goal, 2..9 are the (optional) premises.
        # Program IDs 2..9 are precisely the corresponding public references.
        device = x.device
        batch, length = x.shape[:2]
        if draws is None:
            draws = torch.rand((batch, 8), device=device)
        count = x[:, :, 1].amax(dim=1, keepdim=True)
        valid = self.roles[2:] <= count
        rank = draws.masked_fill(~valid, 2).argsort(stable=True).argsort() + 2
        new_role = torch.cat((self.roles[:2].expand(batch, 2), rank), dim=1)
        ref = programs.long()
        new_program = torch.where(
            ref < 10, new_role.gather(1, ref.clamp_max(9)), ref
        ).to(programs.dtype)
        mapped = new_role.gather(1, x[:, :, 1].long())
        sort_key = mapped.masked_fill(x[:, :, 0] == 0, 10)
        order = sort_key.argsort(stable=True)
        y = x.gather(1, order[:, :, None].expand(-1, -1, 4))
        y[:, :, 1] = mapped.gather(1, order)

        # Reassign variable tokens by order of first occurrence after shuffling.
        words = y[:, :, 0]
        slots = self.old[words.long()]
        pos = torch.arange(length, device=device).expand(batch, length)
        first = torch.full((batch, 33), length, device=device)
        first.scatter_reduce_(1, slots, pos.masked_fill(slots == 32, length), "amin")
        new_slot = first.argsort(stable=True).argsort().gather(1, slots)
        y[:, :, 0] = torch.where(slots == 32, words, self.tokens[new_slot])
        return y, new_program
