import sys
input = sys.stdin.readline


def debug(*args):
    # Debug output -> stderr, so it shows in ./cf test but never breaks the
    # answer comparison (which only reads stdout). Use print() for real output.
    print(*args, file=sys.stderr)


def solve():
    pass


def main():
    t = 1
    # t = int(input())          # uncomment for multi-testcase problems
    for _ in range(t):
        solve()


if __name__ == "__main__":
    main()
