import re
from collections import defaultdict
from fractions import Fraction

EXAMPLE = '''\
A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B
'''

AT = re.compile(r'(\w+) is at (-?\d+),(-?\d+)$')
FROM = re.compile(r'(\w+) is ([+-]\d+),([+-]\d+) from (\w+)$')
BETWEEN = re.compile(r'(\w+) is between (\w+) and (\w+)$')


def parse(text):
    # name -> list of rules; a name may be defined more than once
    rules = defaultdict(list)
    for line in text.strip().splitlines():
        if m := AT.match(line):
            name, x, y = m.groups()
            rules[name].append(('at', (Fraction(x), Fraction(y))))
        elif m := FROM.match(line):
            name, dx, dy, base = m.groups()
            rules[name].append(('from', (Fraction(dx), Fraction(dy)), base))
        elif m := BETWEEN.match(line):
            name, a, b = m.groups()
            rules[name].append(('between', a, b))
        else:
            raise ValueError(f'unparsed line: {line!r}')
    return rules


def evaluate(rule, known):
    # the point a rule gives, or None if its inputs aren't known yet
    kind = rule[0]
    if kind == 'at':
        return rule[1]
    if kind == 'from':
        (dx, dy), base = rule[1], rule[2]
        if base not in known:
            return None
        x, y = known[base]
        return x + dx, y + dy
    a, b = rule[1], rule[2]
    if a not in known or b not in known:
        return None
    (ax, ay), (bx, by) = known[a], known[b]
    return (ax + bx) / 2, (ay + by) / 2


def resolve(rules):
    # sweep until nothing new resolves; loops and dead ends just stay unknown
    known = {}
    changed = True
    while changed:
        changed = False
        for name, options in rules.items():
            if name in known:
                continue
            for rule in options:
                if (point := evaluate(rule, known)) is not None:
                    known[name] = point
                    changed = True
                    break
    return known


def conflicts(rules, known):
    # names whose resolvable rules disagree about where they are
    found = {}
    for name, options in rules.items():
        points = {p for rule in options if (p := evaluate(rule, known)) is not None}
        if len(points) > 1:
            found[name] = points
    return found


def fmt(point):
    return ','.join(str(c) for c in point)


# --- Part 2: deduce backwards with a weighted union-find ---

ZERO = (Fraction(0), Fraction(0))
# a pseudo-location at 0,0: "N is at p" becomes "N is p from ORIGIN",
# so "has coordinates" just means "in the same group as ORIGIN"
ORIGIN = '@'

# a backwards example: M and H are never located, but the two midpoints force X = J
BACKWARDS_EXAMPLE = '''\
M is between X and H
M is between H and J
J is at 10,20
'''


def add(p, q):
    return p[0] + q[0], p[1] + q[1]


def sub(p, q):
    return p[0] - q[0], p[1] - q[1]


def scale(k, p):
    return k * p[0], k * p[1]


class Groups:
    # every name points at a parent, with offset[n] = pos(n) - pos(parent);
    # following parents reaches the group's root
    def __init__(self):
        self.parent = {}
        self.offset = {}

    def find(self, name):
        # -> (root, pos(name) - pos(root)), flattening the path as we go
        path = []
        node = name
        while self.parent.get(node, node) != node:
            path.append(node)
            node = self.parent[node]
        root = node
        total = ZERO
        for m in reversed(path):  # nearest the root first
            total = add(self.offset[m], total)
            self.parent[m] = root
            self.offset[m] = total
        return root, (self.offset[name] if path else ZERO)

    def union(self, a, b, d):
        # record pos(a) = pos(b) + d; True if this joined two groups
        ra, oa = self.find(a)
        rb, ob = self.find(b)
        if ra == rb:
            if oa != add(ob, d):
                raise ValueError(f'contradiction: {a} vs {b}')
            return False
        # pos(ra) = pos(a) - oa = pos(b) + d - oa = pos(rb) + ob + d - oa
        self.parent[ra] = rb
        self.offset[ra] = sub(add(ob, d), oa)
        return True

    def locate(self, name):
        # coordinates of name, or None if its group isn't tied to ORIGIN
        root, o = self.find(name)
        origin_root, origin_o = self.find(ORIGIN)
        if root != origin_root:
            return None
        return sub(o, origin_o)


def between_step(groups, n, a, b):
    # 2N = A + B: if any two are in one group, the third joins it
    rn, on = groups.find(n)
    ra, oa = groups.find(a)
    rb, ob = groups.find(b)
    if rn == ra:  # B = 2N - A, so B - A = 2(N - A)
        return groups.union(b, a, scale(2, sub(on, oa)))
    if rn == rb:
        return groups.union(a, b, scale(2, sub(on, ob)))
    if ra == rb:  # N = (A + B) / 2, so N - A = (B - A) / 2
        return groups.union(n, a, scale(Fraction(1, 2), sub(ob, oa)))
    return False


def pair_step(groups, betweens):
    # two midpoint rules N1 = (A1+B1)/2 and N2 = (A2+B2)/2 with N1 - N2 = k and
    # A1 - A2 = j (both already related) force B1 - B2 = 2k - j
    changed = False
    seen = {}
    for n, a, b in betweens:
        for end, other in ((a, b), (b, a)):
            rn, on = groups.find(n)
            re_, oe = groups.find(end)
            key = (rn, re_)
            if key not in seen:
                seen[key] = (on, oe, other)
                continue
            on2, oe2, other2 = seen[key]
            k, j = sub(on, on2), sub(oe, oe2)
            changed |= groups.union(other, other2, sub(scale(2, k), j))
    return changed


def deduce(rules):
    groups = Groups()
    betweens = []
    for name, options in rules.items():
        for rule in options:
            if rule[0] == 'at':
                groups.union(name, ORIGIN, rule[1])
            elif rule[0] == 'from':
                groups.union(name, rule[2], rule[1])
            else:
                betweens.append((name, rule[1], rule[2]))
    changed = True
    while changed:
        changed = False
        for n, a, b in betweens:
            changed |= between_step(groups, n, a, b)
        changed |= pair_step(groups, betweens)
    return groups


def main():
    example = parse(EXAMPLE)
    example_known = resolve(example)
    assert example_known['SHOVEL'] == (10185, 13797)
    assert 'G' not in example_known  # depends on undefined H
    assert not conflicts(example, example_known)

    example_groups = deduce(example)
    assert example_groups.locate('SHOVEL') == (10185, 13797)
    assert example_groups.locate('G') is None
    backwards = deduce(parse(BACKWARDS_EXAMPLE))
    assert backwards.locate('X') == (10, 20)
    assert backwards.locate('M') is None

    with open('day_07.input') as f:
        rules = parse(f.read())
    known = resolve(rules)
    bad = conflicts(rules, known)
    for name, points in bad.items():
        print(f'conflict: {name} -> {sorted(fmt(p) for p in points)}')
    print(f'Resolved {len(known)} of {len(rules)} names')
    print(f'Part 1: {fmt(known["SHOVEL"])}')

    groups = deduce(rules)
    for name, point in known.items():
        assert groups.locate(name) == point, f'part 2 disagrees on {name}'
    print(f'Part 2: X is at {fmt(groups.locate("X"))}')


if __name__ == '__main__':
    main()
