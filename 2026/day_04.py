def period_works(barcode, p):
    # every residue class mod p must agree on its known colors
    for r in range(p):
        known = {c for c in barcode[r::p] if c != '?'}
        if len(known) > 1:
            return False
    return True


def min_instructions(barcode):
    # p == len(barcode) always works; max(1, ...) covers an empty line
    return next(p for p in range(1, max(1, len(barcode)) + 1) if period_works(barcode, p))


def main():
    with open('day_04.input') as f:
        # the input is one giant barcode wrapped across lines
        barcode = ''.join(f.read().split())
    example = ['rgbrgbrgbr', '?rv', 'o??v???y', '??bg?v??', '??b?????', '???']
    assert [min_instructions(b) for b in example] == [3, 2, 5, 4, 1, 1]
    print(f'Part 1: {min_instructions(barcode):,} instructions')


if __name__ == '__main__':
    main()
