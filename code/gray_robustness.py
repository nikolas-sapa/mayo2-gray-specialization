#!/usr/bin/env python3
"""Robustness map for the MAYO2 Gray-code amortized specialization accounting.

Extends gray_cost.py: recomputes the 36-bit-convention totals as a function of
the per-word XOR cost c and the matrix exponent omega. Reproduces Table
'robust' of the revised note. Self-contained, stdlib only.
"""
import math

BLOCKS = (2, 2, 2, 2)
GUESSES = 32
DOMAIN = 145
M_RED = 18

BASE_36_281 = 142.2050   # 36-bit convention, omega=2.81, no specialization
BASE_36_3   = 142.9335   # 36-bit convention, omega=3,   no specialization
BASE_16     = 140.7818   # 16-bit convention, no specialization


def logsum2(values):
    m = max(values)
    return m + math.log2(sum(2.0 ** (v - m) for v in values))


def full_expected(c):
    """Expected bit cost per Gray flip, full-map accounting, word cost c."""
    sizes = []
    s = GUESSES
    for b in BLOCKS:
        sizes.append(s)
        s += b
    mult_counts = {}
    prev = 0
    for i, size in enumerate(sizes):
        cnt = size - prev
        if cnt:
            mult = len(sizes) - i
            mult_counts[mult] = mult_counts.get(mult, 0) + cnt
        prev = size

    def cost_one(size):
        return c * M_RED * (DOMAIN - 1) + M_RED * 2 * c

    mult_cost = {m: sum(cost_one(sizes[-j]) for j in range(1, m + 1))
                 for m in mult_counts}
    bits = []
    pos = 0
    for mult in sorted(mult_counts):
        for _ in range(mult_counts[mult] * 4):
            bits.append((pos, mult))
            pos += 1
    return sum((2.0 ** (-(pos + 1))) * mult_cost[mult] for pos, mult in bits)


def block_cost(c):
    total = 0
    for b in BLOCKS:
        field_xors = b * (b + GUESSES)
        total += c * field_xors + b * 2 * c
    return total


def main():
    # sanity against the pinned artifact at c=4
    assert abs(full_expected(4) - 10553.2235) < 0.01, full_expected(4)
    assert block_cost(4) == 1152

    print("Robustness map (36-bit convention), log2 bit ops, target 2^143")
    print(f"{'c':>3} {'omega':>5} {'full-map':>12} {'block-spec':>12} {'block margin':>13}")
    for c in (4, 5, 6, 8):
        fs = GUESSES * 4 + math.log2(full_expected(c))
        bs = GUESSES * 4 + math.log2(block_cost(c))
        for omega, base in ((2.81, BASE_36_281), (3.0, BASE_36_3)):
            tf = logsum2([base, fs])
            tb = logsum2([base, bs])
            ft = " ABOVE" if tf >= 143 else ""
            bt = " ABOVE" if tb >= 143 else ""
            print(f"{c:>3} {omega:>5} 2^{tf:.4f}{ft:>6} 2^{tb:.4f}{bt:>6} {143-tb:>13.4f}")
    print("\n16-bit convention:")
    for c in (4, 5, 6):
        fs = GUESSES * 4 + math.log2(full_expected(c))
        bs = GUESSES * 4 + math.log2(block_cost(c))
        print(f"  c={c}: full 2^{logsum2([BASE_16, fs]):.4f}  "
              f"block 2^{logsum2([BASE_16, bs]):.4f}")


if __name__ == "__main__":
    main()
