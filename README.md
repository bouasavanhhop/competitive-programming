# Competitive Programming — local Codeforces workflow

Solve Codeforces problems on your machine in Python: pull the sample tests from
the problem page with one click, add your own edge cases, and run everything with
a single command. **Standard library only — nothing to `pip install`.**

---

## One-time setup

Install the **Competitive Companion** browser extension:

- Chrome: <https://chromewebstore.google.com/detail/competitive-companion/cjnmckjndlpiamhfimnnjmnckgghkjbl>
- Firefox: <https://addons.mozilla.org/firefox/addon/competitive-companion/>

That's the only setup. Its default port list already includes `10043` (the
listener's port), so there's nothing to configure.

> **Why an extension and not just an API/scraper?** Codeforces sits behind
> Cloudflare's JavaScript challenge, so `curl`/`urllib`/`requests` all get a 403
> "Just a moment…" page — a plain scraper can't reach the samples. The official
> Codeforces API *is* reachable but only returns metadata (name, rating, tags),
> **not** sample tests. The extension runs inside your browser, which has already
> cleared Cloudflare, so it can read the samples off the page and hand them to us.

---

## The workflow

You found a problem you want to solve. Here's the whole loop.

### 1. Start the listener (once per session)

```bash
./cf listen
```

Leave it running. It waits on `http://127.0.0.1:10043` for your browser. One
listener handles as many problems as you like.

### 2. Grab the problem from your browser

Open the problem page (e.g. `https://codeforces.com/problemset/problem/1613/C`)
and **click the green (+) icon** in the toolbar. The listener prints a
confirmation and creates:

```
problems/1613C-Poisoned-Dagger/
├── sol.py          copy of the template, ready to edit
├── samples/1.in    sample input from the page
└── samples/1.out   expected output
```

On a contest, leave `listen` running and click through every problem — they all
get scaffolded at once. Works for AtCoder, CSES, and other Competitive-Companion
sites too (non-Codeforces problems get a name-based directory).

### 3. Solve it

```bash
$EDITOR problems/1613C-Poisoned-Dagger/sol.py
```

See [Solution templates](#solution-templates) below for the two styles.

### 4. Test against the samples

```bash
./cf test 1613C
```

You type just the **code** (`1613C`); it resolves to the full directory name.
Output is per-case with timing:

```
PASS samples/1 (11ms)
1/1 checked case(s) passed — all green!
```

On a mismatch you get a line-by-line diff (expected vs. got); crashes show as
`RUNTIME ERROR` with stderr, and slow runs as `TIMEOUT` (>10s).

### 5. Add your own edge cases (optional)

The single sample rarely covers everything. Drop files into `custom/`:

```bash
printf '1\n2 5\n1 5\n' > problems/1613C-Poisoned-Dagger/custom/1.in
printf '3\n'           > problems/1613C-Poisoned-Dagger/custom/1.out   # optional
./cf test 1613C
```

- `.in` **with** a matching `.out` → checked (PASS/FAIL + diff).
- `.in` **without** a `.out` → just prints your program's output (handy for
  scratch experiments and stress cases).

### 6. Keep it

```bash
git add -A && git commit -m "Solve 1613C"
```

---

## Commands

| Command | What it does |
|---|---|
| `./cf listen` | Receive problems from Competitive Companion (leave running). |
| `./cf test <code>` | Run `sol.py` against every sample + custom case. Run with no arg from inside a problem dir. |
| `./cf edit <code>` | Print the path to a problem's `sol.py`. |
| `./cf new <code>` | Best-effort direct HTTP fetch. Usually Cloudflare-blocked — prefer `listen`. |

`<code>` is the short id like `1613C`; it resolves to `1613C-Poisoned-Dagger`.

---

## Layout

```
cf                    dispatcher: ./cf {listen|test|new|edit}
bin/listen.py         receives samples from Competitive Companion (primary path)
bin/fetch.py          best-effort direct HTTP fetch (often Cloudflare-blocked)
bin/test.py           runs sol.py against all cases and diffs the output
template/sol.py       starter template copied into each new problem
problems/<code>-<Name>/
  sol.py              your solution
  samples/N.in N.out  fetched from the problem page
  custom/N.in N.out   your own cases — add freely
```

---

## Solution templates

Every new problem starts from `template/sol.py`: a minimal skeleton with fast
stdin wired up. For multi-test problems (first line is `t`), uncomment the
`t = int(input())` line.

**HackerRank-style skeletons** are also available: the boilerplate parses stdin
and calls a `solve(...)` that *returns* the answer, so you only write logic — no
I/O. The exact signature depends on the problem's input format, so ask for one
per problem and it gets written into that problem's `sol.py`. Example for 1613C:

```python
def solve(n, h, a):
    # n: attacks, h: health, a: attack times — return the min poison duration k
    ...
```

---

## Debugging

`print()` goes to **stdout**, which *is* your answer — debugging with it corrupts
your output and fails tests. Send debug output to **stderr** instead: the judge
and `./cf test` ignore stderr for the comparison, but the runner **displays it**
as a dimmed log under each case (PASS or FAIL).

The template gives you a helper:

```python
def debug(*args):
    print(*args, file=sys.stderr)   # shows in ./cf test, never affects the answer
```

```
PASS samples/1 (11ms)
    ┌ stderr (debug)
    │ read a = 2 b = 3
    │ computing sum...
```

So: `print(...)` for the real answer, `debug(...)` for everything else.

## How comparison works

`./cf test` normalizes both your output and the expected output by stripping
trailing whitespace on each line and dropping trailing blank lines, then compares
line by line. This matches how Codeforces' token checker usually behaves, so
harmless spacing differences don't cause false failures.

---

## Troubleshooting

- **`501 Unsupported method ('GET')` in the browser.** Harmless — you opened the
  listener's port directly. The extension uses POST; a GET just gets a friendly
  "listener is running" message. Your (+) clicks still work.
- **`Could not bind port 10043: Address already in use`.** A listener is already
  running. Reuse it, or stop the old one: `pkill -f bin/listen.py`.
- **Clicked (+) but nothing appeared.** Make sure `./cf listen` is running in a
  terminal, and that the extension's port list includes `10043` (it does by
  default). Re-click on the problem page.
- **`./cf new` fails with HTTP 403.** Expected — Cloudflare blocks direct
  scraping. Use `./cf listen` + the extension instead.
