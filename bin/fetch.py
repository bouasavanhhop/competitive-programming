#!/usr/bin/env python3
"""Fetch Codeforces sample test cases into a local problem directory.

Usage:
    python3 bin/fetch.py 1985A
    python3 bin/fetch.py 1985/A
    python3 bin/fetch.py https://codeforces.com/contest/1985/problem/A
    python3 bin/fetch.py https://codeforces.com/problemset/problem/1985/A

Creates:  problems/<contest><index>/
              sol.py              (copied from template/, only if missing)
              samples/N.in N.out  (parsed from the problem page)
              custom/             (empty, for your own test cases)

Standard library only — no pip installs required.
"""
import html
import os
import re
import sys
import urllib.error
import urllib.request

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/122.0 Safari/537.36")


def parse_target(arg):
    """Return (contest, index, url) from a URL or shorthand like 1985A / 1985/A."""
    arg = arg.strip()
    # Full Codeforces URL of any of the common shapes.
    for pat in (
        r"(?:contest|gym)/(\d+)/problem/([A-Za-z]\d*|\d+)",
        r"problemset/problem/(\d+)/([A-Za-z]\d*|\d+)",
    ):
        m = re.search(pat, arg)
        if m:
            contest, index = m.group(1), m.group(2)
            return contest, index, url_for(contest, index)
    # Shorthand: 1985A, 1985/A, "1985 A".
    m = re.fullmatch(r"(\d+)[\s/]*([A-Za-z]\d*|\d+)", arg)
    if m:
        contest, index = m.group(1), m.group(2)
        return contest, index, url_for(contest, index)
    sys.exit(f"Could not understand problem reference: {arg!r}")


def url_for(contest, index):
    return f"https://codeforces.com/problemset/problem/{contest}/{index.upper()}"


def fetch_html(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        sys.exit(f"HTTP {e.code} fetching {url}\n"
                 "If this is a gym/contest problem, pass the full contest URL.")
    except Exception as e:  # noqa: BLE001
        sys.exit(f"Failed to fetch {url}: {e}")


def clean_block(raw):
    """Turn the inner HTML of a <pre> sample block into plain text."""
    # Each Codeforces sample line may be wrapped in its own <div>; </div> and
    # <br> both mark line breaks.
    text = re.sub(r"(?i)<br\s*/?>", "\n", raw)
    text = re.sub(r"(?i)</div>", "\n", text)
    text = re.sub(r"<[^>]+>", "", text)          # strip remaining tags
    text = html.unescape(text)
    lines = [ln.rstrip() for ln in text.split("\n")]
    while lines and lines[0] == "":
        lines.pop(0)
    while lines and lines[-1] == "":
        lines.pop()
    return "\n".join(lines) + "\n" if lines else ""


def parse_samples(page):
    inputs = re.findall(r'<div class="input">.*?<pre>(.*?)</pre>', page, re.DOTALL)
    outputs = re.findall(r'<div class="output">.*?<pre>(.*?)</pre>', page, re.DOTALL)
    pairs = list(zip(inputs, outputs))
    return [(clean_block(i), clean_block(o)) for i, o in pairs]


def parse_name(page):
    """Problem title, e.g. 'Watermelon' (leading 'A. ' stripped)."""
    m = re.search(r'problem-statement.*?<div class="title">(.*?)</div>',
                  page, re.DOTALL)
    if not m:
        return ""
    name = html.unescape(re.sub(r"<[^>]+>", "", m.group(1))).strip()
    return re.sub(r"^\s*[A-Za-z0-9]+\.\s*", "", name)


def slugify(name):
    return re.sub(r"[^A-Za-z0-9]+", "-", name or "").strip("-")


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: fetch.py <problem-url-or-id>   e.g. fetch.py 1985A")
    contest, index, url = parse_target(sys.argv[1])
    code = f"{contest}{index.upper()}"
    print(f"Fetching {code} from {url}")

    page = fetch_html(url)
    samples = parse_samples(page)
    if not samples:
        sys.exit("No samples found. The page layout may have changed, or the "
                 "problem reference is wrong. Try the full problem URL.")
    slug = slugify(parse_name(page))
    pid = f"{code}-{slug}" if slug else code

    pdir = os.path.join(REPO, "problems", pid)
    sdir = os.path.join(pdir, "samples")
    os.makedirs(sdir, exist_ok=True)
    os.makedirs(os.path.join(pdir, "custom"), exist_ok=True)

    # Clear stale samples so re-fetching is clean.
    for f in os.listdir(sdir):
        os.remove(os.path.join(sdir, f))
    for n, (inp, out) in enumerate(samples, 1):
        with open(os.path.join(sdir, f"{n}.in"), "w") as f:
            f.write(inp)
        with open(os.path.join(sdir, f"{n}.out"), "w") as f:
            f.write(out)

    sol = os.path.join(pdir, "sol.py")
    if not os.path.exists(sol):
        with open(os.path.join(REPO, "template", "sol.py")) as f:
            tmpl = f.read()
        with open(sol, "w") as f:
            f.write(tmpl)

    print(f"Wrote {len(samples)} sample(s) to {os.path.relpath(sdir, REPO)}/")
    print(f"Solve in: {os.path.relpath(sol, REPO)}")
    print(f"Test with: ./cf test {pid}")


if __name__ == "__main__":
    main()
