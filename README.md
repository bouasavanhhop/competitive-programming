# Competitive Programming — local Codeforces workflow

Solve Codeforces problems locally in Python, with sample test cases pulled from
the problem page plus room for your own custom cases. Standard library only —
nothing to `pip install`.

## One-time setup: Competitive Companion

Codeforces sits behind Cloudflare's JavaScript challenge, so a plain HTTP
scraper can't grab samples. Instead we receive them from your browser, which has
already cleared Cloudflare. Install the extension once:

- Chrome: <https://chromewebstore.google.com/detail/competitive-companion/cjnmckjndlpiamhfimnnjmnckgghkjbl>
- Firefox: <https://addons.mozilla.org/firefox/addon/competitive-companion/>

Its default port list already includes `10043` (our listener), so no config.

## Quick start

```bash
./cf listen                 # leave running in a terminal
# open a Codeforces problem in your browser, click the green (+) icon
$EDITOR problems/1985A/sol.py
./cf test 1985A             # run sol.py against every test case
```

Leave `./cf listen` running and click through a whole contest to grab every
problem at once. Works for AtCoder, CSES, and other Competitive-Companion sites
too (they get a name-based directory instead of a numeric id).

> `./cf new 1985A` still exists as a best-effort direct HTTP fetch, but
> Codeforces' Cloudflare challenge blocks it most of the time. Prefer `listen`.

## Layout

```
cf                      dispatcher: ./cf {listen|test|new|edit} [args]
bin/listen.py           receives samples from Competitive Companion (primary)
bin/fetch.py            best-effort direct HTTP fetch (often Cloudflare-blocked)
bin/test.py             runs sol.py against all cases and diffs the output
template/sol.py         starter template copied into each new problem
problems/<code>-<Name>/    e.g. problems/4A-Watermelon/
  sol.py                your solution
  samples/N.in N.out    fetched from Codeforces
  custom/N.in N.out     your own cases — add freely
```

Directories are named `<code>-<Name>` (e.g. `4A-Watermelon`), but commands take
just the code: `./cf test 4A` resolves to `4A-Watermelon` automatically.

## Custom test cases

Drop matching files into a problem's `custom/` directory:

```bash
printf '3\n1 2 3\n' > problems/4A-Watermelon/custom/1.in
printf '6\n'        > problems/4A-Watermelon/custom/1.out   # optional
./cf test 4A
```

- A `.in` **with** a matching `.out` is checked (PASS/FAIL + line diff).
- A `.in` **without** a `.out` just prints your program's output — handy for
  scratch experiments or stress testing.

## Notes

- Comparison ignores trailing whitespace and trailing blank lines, matching how
  Codeforces' token checker usually behaves.
- Re-running `./cf new <id>` re-downloads samples but never overwrites `sol.py`.
- Codeforces has no public API for sample tests, so `fetch.py` scrapes the HTML.
  If a fetch ever returns nothing, the page layout may have changed — pass the
  full problem URL, or paste the samples into `custom/` by hand.
