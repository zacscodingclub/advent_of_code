PATTERN = 'roygbv'
INDEX = {color: i for i, color in enumerate(PATTERN)}


def distance(directions):
    total = 0
    current = 0
    for color in directions:
        target = INDEX[color]
        # always moves at least 1, so a repeated color is a full lap
        total += (target - current - 1) % len(PATTERN) + 1
        current = target
    return total


def rearrange(directions):
    # use up the r's we start on, then work backward through the pattern: v, b, g, y, o
    return ''.join(sorted(directions, key=lambda color: -INDEX[color] % len(PATTERN)))


def main():
    with open('day_02.input') as f:
        directions = f.read().strip()
    print(distance(directions))
    print(distance(rearrange(directions)))


if __name__ == '__main__':
    main()
