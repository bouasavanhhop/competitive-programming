import sys
input = sys.stdin.readline


def solve():
    w = int(input())
    # Two positive even parts exist iff w is even and w > 2.
    print("YES" if w % 2 == 0 and w > 2 else "NO")


def main():
    t = 1
    for _ in range(t):
        solve()


if __name__ == "__main__":
    main()
