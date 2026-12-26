#!/usr/bin/env python3
"""Precomputed verified answer cache.

Zero-inference answers for recurring questions. Every entry carries a
source and an expiry date; expired entries are misses, never served --
a stale answer is worse than no answer.

Usage:
  answer_cache.py put "<question>" "<answer>" --source S [--days N]
  answer_cache.py get "<question>"     # exit 0 hit, exit 10 miss/expired
  answer_cache.py list

Matching is token-overlap: a cached question matches when at least 60%
of its (normalized) tokens appear in the query. Cache file:
--cache PATH, else $ANSWER_CACHE_FILE, else ~/.answer-cache.json.
Writes are atomic (tmp file + rename).
"""
import argparse, datetime, json, os, re, sys

DEFAULT_CACHE = os.environ.get(
    "ANSWER_CACHE_FILE", os.path.expanduser("~/.answer-cache.json"))
MATCH_THRESHOLD = 0.6

def tokens(q):
    return re.sub(r"[^a-z0-9 ]", "", (q or "").lower()).split()

def load(path):
    try:
        data = json.load(open(path))
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}

def save(path, data):
    parent = os.path.dirname(os.path.abspath(path))
    os.makedirs(parent, exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(data, f, indent=1, sort_keys=True)
    os.replace(tmp, path)

def find(cache, question):
    """Return (key, entry, score) for the best token-overlap match."""
    qk = set(tokens(question))
    best, score = None, 0.0
    for k, v in cache.items():
        kt = set(k.split())
        s = len(qk & kt) / max(1, len(kt))
        if s > score:
            best, score = (k, v), s
    if best and score >= MATCH_THRESHOLD:
        return best[0], best[1], score
    return None, None, score

def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("cmd", choices=["get", "put", "list"])
    ap.add_argument("q", nargs="?")
    ap.add_argument("a", nargs="?")
    ap.add_argument("--source", default="")
    ap.add_argument("--days", type=int, default=30)
    ap.add_argument("--cache", default=DEFAULT_CACHE)
    x = ap.parse_args(argv)
    cache = load(x.cache)
    today = datetime.date.today()
    if x.cmd == "list":
        for k, v in sorted(cache.items()):
            print(f"{k} | expires {v.get('expires')} | {v.get('source')}")
        return 0
    if not x.q or not tokens(x.q):
        print("error: question required", file=sys.stderr)
        return 2
    if x.cmd == "put":
        if not x.a:
            print("error: answer required", file=sys.stderr)
            return 2
        if x.days < 0:
            print("error: --days must be >= 0", file=sys.stderr)
            return 2
        exp = (today + datetime.timedelta(days=x.days)).isoformat()
        cache[" ".join(tokens(x.q))] = {
            "answer": x.a, "source": x.source,
            "expires": exp, "set": today.isoformat()}
        save(x.cache, cache)
        print(f"cached until {exp}")
        return 0
    # get
    k, v, _score = find(cache, x.q)
    if v is None:
        print("MISS")
        return 10
    if str(v.get("expires", "")) < today.isoformat():
        print(f"MISS expired {v.get('expires')}: {k}")
        return 10
    print(f"HIT ({k}, source {v.get('source')}, expires {v.get('expires')}):\n{v.get('answer')}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
