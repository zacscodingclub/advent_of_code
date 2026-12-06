def press(button, v, max_value=None):
    result = apply(button, v)
    # safety feature: a press that would overflow the screen does nothing
    if max_value is not None and result > max_value:
        return v
    return result


def apply(button, v):
    if button == 'oct':
        return int(format(v, 'o'))
    if button == 'bksp':
        return v // 10
    if '->' in button:
        a, b = button.split('->')
        # int() drops any leading zeros the replacement creates
        return int(str(v).replace(a, b))
    if button.startswith('*'):
        return v * int(button[1:])
    if button.startswith('/'):
        d = int(button[1:])
        assert d != 0, 'divide-by-zero button'
        return v // d
    # plain number: append (or replace a lone 0)
    return int(button) if v == 0 else int(str(v) + button)


def reachable(buttons, presses=None, max_value=None):
    # presses=None: keep going until no new values appear (needs max_value to terminate)
    seen = frontier = {0}
    rounds = 0
    while frontier and (presses is None or rounds < presses):
        frontier = {press(b, v, max_value) for v in frontier for b in buttons}
        if presses is None:
            frontier -= seen
        seen = seen | frontier
        rounds += 1
    return seen


def parse(text):
    return [tok.strip('[]') for tok in text.split()]


def main():
    with open('day_05.input') as f:
        buttons = parse(f.read())
    example = parse('[9] [*9] [/2] [1->9] [oct] [bksp]')
    assert sum(reachable(example, presses=3)) == 4268
    assert sum(reachable(example, max_value=9999)) == 35332647
    print(f'Part 1: {sum(reachable(buttons, presses=3)):,}')
    print(f'Part 2: {sum(reachable(buttons, max_value=9999)):,}')


if __name__ == '__main__':
    main()
