
from collections import Counter
import heapq


def bottom_ids(ids, k=3):
    return heapq.nsmallest(k, Counter(ids).items(), key=lambda kv: kv[1])

def top_ids(ids, k=3):
    return Counter(ids).most_common(k)

def main():
    with open('day_01.input') as f:
        ids = f.read().split()

    top_product = 1
    for id_, count in top_ids(ids):
        top_product *= int(id_)
        print(id_, count)
    print(top_product)

    bottom_product = 1
    for id_, count in bottom_ids(ids):
        bottom_product *= int(id_)
        print(id_, count)
    print(bottom_product)

if __name__ == '__main__':
    main()