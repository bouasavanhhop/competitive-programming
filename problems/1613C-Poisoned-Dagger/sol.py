import sys
from bisect import bisect_left

def debug(*args):
    print(*args, file=sys.stderr)

def solve(n, h, a):
    """One test case. Parsing is done for you — just return the answer.

    n : int        number of attacks
    h : int        monster's health (must drop to <= 0 to die)
    a : list[int]  attack seconds, strictly increasing, length n

    Return the minimum poison duration k (an int).
    """
    # binary search on h, each step divide h by 2
    # instead of O(n) with get O(log n)

    k = h
    l = 1
    r = h

    while l <= r:
        mid = (l + r) // 2

        sum = 0
        for i in range(len(a) - 1):
            sum += min(mid, a[i + 1] - a[i])
        sum += mid

        if sum >= h:
            k = mid
            r = mid - 1
        else:
            l = mid + 1

    return k


def main():
    data = sys.stdin.buffer.read().split()
    idx = 0
    t = int(data[idx]); idx += 1
    out = []
    for _ in range(t):
        n = int(data[idx]); h = int(data[idx + 1]); idx += 2
        a = [int(data[idx + i]) for i in range(n)]; idx += n
        out.append(str(solve(n, h, a)))
    sys.stdout.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
