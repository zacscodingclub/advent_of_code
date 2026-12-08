import re
from math import isqrt

EXAMPLE = '''\
Seed: abcde
Password start: 60
Password length: 8
'''


def parse(text):
    seed = re.search(r'Seed:\s*(\w+)', text).group(1)
    start = int(re.search(r'Password start:\s*(\d+)', text).group(1))
    length = int(re.search(r'Password length:\s*(\d+)', text).group(1))
    return seed, start, length


def solve(seed, start, length):
    # positions are 1-based in the puzzle; convert only at the two slices
    end = start + length - 1
    chars = list(seed)
    n = 1
    while len(chars) < end:
        assert 2 * n - 1 <= len(chars), f'step {n} window runs past the end'
        window = chars[n - 1:2 * n - 1]  # positions n..2n-1
        chars.extend(reversed(window))
        n += 1
    return ''.join(chars[start - 1:start - 1 + length])


def trace(seed, p):
    # follow 1-based position p back through the copies until it's in the seed
    L = len(seed)
    while p > L:
        # step k writes positions T(k)+1..T(k)+k, where T(k) = L + k(k-1)/2
        k = max(1, (1 + isqrt(8 * (p - L))) // 2)
        while L + k * (k - 1) // 2 >= p:
            k -= 1
        while L + k * (k + 1) // 2 < p:
            k += 1
        i = p - (L + k * (k - 1) // 2)  # 1..k within step k's block
        p = 2 * k - i  # undo the reversal: window starts at position k
    return seed[p - 1]


def solve_big(seed, start, length):
    return ''.join(trace(seed, p) for p in range(start, start + length))


def main():
    assert solve(*parse(EXAMPLE)) == 'dceacbed'
    assert solve_big(*parse(EXAMPLE)) == 'dceacbed'
    full = solve('abcde', 1, 10_000)
    assert all(trace('abcde', p) == full[p - 1] for p in range(1, 10_001))

    with open('day_08.input') as f:
        seed, start, length = parse(f.read())
    part1 = solve(seed, start, length)
    assert solve_big(seed, start, length) == part1
    print(f'Part 1: {part1}')
    print(f'Part 2: {solve_big(seed, start + 100_000_000_000_000, length)}')


if __name__ == '__main__':
    main()
