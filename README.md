# answer-cache

Free, open-source (MIT), single-file, dependency-free Python. A
precomputed verified-answer cache for recurring questions: answer once
(with a source), serve from cache until the entry expires.

## Why

Agents and scripts re-derive the same facts every run, burning tokens
and time -- and occasionally re-deriving them *differently*. Cache the
verified answer with its source and an expiry; after expiry it is a
miss, never a stale answer served as current.

## Usage

```sh
python3 answer_cache.py put "what is the registry top-up price" \
  "$1 per 1,000 records" --source "registry docs 2026-12-25" --days 30

python3 answer_cache.py get "what is the registry top-up price?"
# HIT (..., source registry docs 2026-12-25, expires ...):
# $1 per 1,000 records        (exit 0)

python3 answer_cache.py get "something never cached"
# MISS                        (exit 10 -- caller does the real lookup)

python3 answer_cache.py list
```

## Semantics

- Matching is normalized token overlap: a cached question matches when
  >= 60% of its tokens appear in the query, so punctuation/casing and
  small wording additions still hit.
- Every entry stores `answer`, `source`, `set`, and `expires`.
  Expired entries return `MISS expired ...` with exit 10.
- Cache file: `--cache PATH`, else `$ANSWER_CACHE_FILE`, else
  `~/.answer-cache.json`. Writes are atomic (tmp file + rename); a
  corrupt/missing cache file reads as empty rather than crashing.
- Only cache answers you have verified, and always record the source:
  the source line is what makes a hit trustworthy.

## Install / test

No dependencies (stdlib only, Python 3.8+).

```sh
python3 -m unittest discover -s tests -v
```

## License

MIT -- see [LICENSE](LICENSE). This is a free tool; it is not a paid product.
