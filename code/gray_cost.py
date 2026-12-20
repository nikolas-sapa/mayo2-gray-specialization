#!/usr/bin/env python3
"""Exact Gray-code amortized specialization accounting for the MAYO2 Round-3 model.

Self-contained. No third-party dependencies. Prints the cost table used in the note.
"""
import math

# Published stage log2 costs for the selected MAYO2 Round-3 schedule
# p=4, k=1, B1=8, b0=9, ell=7, blocks=(2,2,2,2), a=5, u=15, r=15, w=40, h=46.
# Source: Ostuzzi 2026/2247 optimizer (16-bit convention) and ngcc MAYO-3
# independent reassessment (36-bit convention, omega=2.81 and omega=3).
STAGES_16 = [139.00, 48.72, 137.00, 140.13]
STAGES_36 = [140.17, 49.89, 138.17, 141.68]
STAGES_36_O3 = [140.17, 49.89, 138.17, 142.64]

# Structural schedule dimensions for MAYO2 Round 3.
BLOCKS = (2, 2, 2, 2)
GUESSES = 32          # M - u - B1 - b0 = 64 - 15 - 8 - 9
DOMAIN = 145          # N_H - u
M_RED = 18            # m - h = 64 - 46
M_Q = 64
Q = 16


def logsum2(values):
    m = max(values)
    return m + math.log2(sum(2.0 ** (v - m) for v in values))


def full_map_expected_cost(blocks=BLOCKS, guesses=GUESSES, domain=DOMAIN, m_red=M_RED):
    """Expected bit cost per Gray flip for full-map incremental specialization.

    A flip updates one nested specialization for each fixed set that contains
    the flipped coordinate. The Gray bit order is chosen so the most frequent
    flips are coordinates in the outermost (largest) fixed set.
    """
    sizes = []
    s = guesses
    for b in blocks:
        sizes.append(s)
        s += b
    # Coordinates in sizes[i-1]..sizes[i)-1 are in the i-th and all later sets.
    mult_counts = {}
    prev = 0
    for i, size in enumerate(sizes):
        cnt = size - prev
        if cnt:
            mult = len(sizes) - i
            mult_counts[mult] = mult_counts.get(mult, 0) + cnt
        prev = size

    def cost_one_specialization(size):
        # Per equation: (domain - size) free-linear XORs + (size - 1)
        # gradient XORs, each a 4-bit XOR, plus conservative 8 bit ops for
        # the constant update. M_red equations in the reduced problem.
        return 4 * m_red * (domain - 1) + m_red * 8

    mult_cost = {
        m: sum(cost_one_specialization(sizes[-j]) for j in range(1, m + 1))
        for m in mult_counts
    }
    bits = []
    pos = 0
    for mult in sorted(mult_counts):
        for _ in range(mult_counts[mult] * 4):
            bits.append((pos, mult))
            pos += 1
    expected = sum((2.0 ** (-(pos + 1))) * mult_cost[mult] for pos, mult in bits)
    return expected, math.log2(expected), sizes, mult_counts


def block_specific_cost(blocks=BLOCKS, guesses=GUESSES):
    """Per-guess bit cost for block-specific Gray specialization.

    A block square problem has b equations and b variables, plus the K guessed
    coordinates. A flip updates b*b linear entries and b*K constant-gradient
    entries, each a 4-bit XOR, plus b conservative 8-bit constant updates.
    """
    total = 0
    for b in blocks:
        field_xors = b * (b + guesses)
        total += 4 * field_xors + b * 8
    return total, math.log2(total)


def main():
    exp_cost, exp_log, sizes, mult_counts = full_map_expected_cost()
    full_stage = GUESSES * 4 + exp_log
    block_ops, block_log = block_specific_cost()
    block_stage = GUESSES * 4 + block_log

    print('MAYO2 Round-3 structural schedule')
    print(f'  blocks={BLOCKS} guesses={GUESSES} domain={DOMAIN} M_red={M_RED}')
    print(f'  nested fixed sets={sizes} multiplicity counts={mult_counts}')
    print()
    print('Gray-code amortized specialization')
    print(f'  full-map: expected bit ops per guess = {exp_cost:.2f}, log2 = {exp_log:.4f}')
    print(f'  full-map stage log2 = {full_stage:.4f}')
    print(f'  block-specific: bit ops per guess = {block_ops}, log2 = {block_log:.4f}')
    print(f'  block-specific stage log2 = {block_stage:.4f}')
    print()
    print('Total log2 bit operations')
    rows = [
        ('16-bit convention, no specialization', STAGES_16),
        ('16-bit convention, full-map Gray specialization', STAGES_16 + [full_stage]),
        ('16-bit convention, block-specific Gray specialization', STAGES_16 + [block_stage]),
        ('36-bit convention, omega=2.81, no specialization', STAGES_36),
        ('36-bit convention, omega=2.81, full-map Gray specialization', STAGES_36 + [full_stage]),
        ('36-bit convention, omega=2.81, block-specific Gray specialization', STAGES_36 + [block_stage]),
        ('36-bit convention, omega=3, full-map Gray specialization', STAGES_36_O3 + [full_stage]),
        ('36-bit convention, omega=3, block-specific Gray specialization', STAGES_36_O3 + [block_stage]),
    ]
    for label, stages in rows:
        total = logsum2(stages)
        print(f'  {label:<64s} 2^{total:.4f}')
    print()
    print('Target: 2^143. 36-bit omega=2.81 full-map result is below target:',
          logsum2(STAGES_36 + [full_stage]) < 143)
    print('36-bit omega=3 block-specific result is below target:',
          logsum2(STAGES_36_O3 + [block_stage]) < 143)


if __name__ == '__main__':
    main()
