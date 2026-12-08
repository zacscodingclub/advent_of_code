import sys
from collections import defaultdict, deque
from math import isqrt

# known corrected positions, used to orient the grid
ANCHORS = {1: (47, 30), 2: (29, 59), 3: (56, 35)}


def parse(text):
    # connections are listed one-sided, so record each in both directions
    graph = defaultdict(set)
    for line in text.split():
        light, others = line.split('-')
        for other in others.split(','):
            graph[int(light)].add(int(other))
            graph[int(other)].add(int(light))
    return graph


def bfs(graph, start):
    dist = {start: 0}
    queue = deque([start])
    while queue:
        cur = queue.popleft()
        for nxt in graph[cur]:
            if nxt not in dist:
                dist[nxt] = dist[cur] + 1
                queue.append(nxt)
    return dist


def middle(graph):
    n = isqrt(len(graph))
    assert n * n == len(graph), f'{len(graph)} lights is not a square grid'
    assert n % 2 == 1, f'{n}x{n} grid has no single middle light'
    corners = [light for light, nbrs in graph.items() if len(nbrs) == 2]
    assert len(corners) == 4, f'expected 4 corners, found {len(corners)}'
    # the middle is the only light n-1 steps from every corner
    dists = [bfs(graph, c) for c in corners]
    centre = [light for light in graph if all(d[light] == n - 1 for d in dists)]
    assert len(centre) == 1, f'expected 1 middle light, found {centre}'
    return centre[0]


def grid_coords(graph):
    # (row, col) in an arbitrary frame: origin corner plus an adjacent corner
    n = isqrt(len(graph))
    corners = [light for light, nbrs in graph.items() if len(nbrs) == 2]
    d0 = bfs(graph, corners[0])
    adjacent = next(c for c in corners if d0[c] == n - 1)
    d1 = bfs(graph, adjacent)
    # d0 = r + c and d1 = r + (n-1-c)
    coords = {}
    for light in graph:
        r = (d0[light] + d1[light] - (n - 1)) // 2
        coords[light] = (r, d0[light] - r)
    return coords


# the 8 orientations of a square: 4 rotations, each optionally mirrored
ORIENTATIONS = [
    lambda r, c: (r, c), lambda r, c: (-r, c),
    lambda r, c: (r, -c), lambda r, c: (-r, -c),
    lambda r, c: (c, r), lambda r, c: (-c, r),
    lambda r, c: (c, -r), lambda r, c: (-c, -r),
]


def locate(graph, anchors):
    # map every light ID to corrected (x, y), using the anchor positions
    local = grid_coords(graph)
    (first, (fx, fy)), *_ = anchors.items()
    matches = []
    for orient in ORIENTATIONS:
        ox, oy = orient(*local[first])
        dx, dy = fx - ox, fy - oy

        def place(light, orient=orient, dx=dx, dy=dy):
            x, y = orient(*local[light])
            return x + dx, y + dy

        if all(place(light) == pos for light, pos in anchors.items()):
            matches.append(place)
    assert len(matches) == 1, f'expected 1 orientation, found {len(matches)}'
    return {light: matches[0](light) for light in graph}


def main():
    with open('day_06.input') as f:
        graph = parse(f.read())
    example = parse('7-8 6-9,8 1-4,6 5-7,6,2 9-2,4 3-1 8-3')
    assert middle(example) == 6
    # example drawn as rows 4 9 2 / 1 6 5 / 3 8 7, placed at (x, y) = (10-row, 20+col)
    example_coords = locate(example, {1: (9, 20), 2: (10, 22), 3: (8, 20)})
    assert example_coords[4] == (10, 20)
    assert example_coords[6] == (9, 21)
    assert example_coords[7] == (8, 22)
    print(f'Part 1: {middle(graph)}')

    # usage: python3 day_06.py ID [ID ...] to look up corrected coordinates
    coords = locate(graph, ANCHORS)
    for arg in sys.argv[1:]:
        print(f'{arg}: {coords[int(arg)]}')


if __name__ == '__main__':
    main()
