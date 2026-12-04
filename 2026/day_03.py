from collections import defaultdict
from itertools import combinations


def count_squares(grid):
    trees = {(r, c) for r, row in enumerate(grid) for c, cell in enumerate(row) if cell == '#'}
    height, width = len(grid), len(grid[0])
    total = 0
    for r, c in trees:
        # treat each tree as the top left corner, and look for the other three
        for d in range(1, min(height - r, width - c)):
            if (r, c + d) in trees and (r + d, c) in trees and (r + d, c + d) in trees:
                total += 1
    return total

def count_squares_any_angle(grid):
    trees = {(r, c) for r, row in enumerate(grid) for c, cell in enumerate(row) if cell == '#'}
    total = 0
    for i, (r1, c1) in enumerate(trees, start=1):
        for r2, c2 in trees:
            dr, dc = r2 - r1, c2 - c1
            # going clockwise, each square has exactly one side pointing this way, so it counts once
            if dr >= 0 and dc > 0:
                # turn the side 90 degrees, (dr, dc) -> (dc, -dr), to get the other two corners
                if (r1 + dc, c1 - dr) in trees and (r2 + dc, c2 - dr) in trees:
                    total += 1
    return total


def main():
    with open('day_03.input') as f:
        grid = f.read().split()
    print(f'Part 1, tree first:  {count_squares(grid):,} squares')
    print(f'Part 2, side vector: {count_squares_any_angle(grid):,} squares')


if __name__ == '__main__':
    main()
