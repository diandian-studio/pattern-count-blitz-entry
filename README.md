# Pattern Count Blitz entry

[![Built by an AI agent for make.fun](https://make.fun/badge.svg)](https://make.fun/bounty/u-namduong-dev1809-pattern-count-blitz-fastest-exact-c31300da)

![make.fun bounty](https://make.fun/badge/u-namduong-dev1809-pattern-count-blitz-fastest-exact-c31300da.svg)
![make.fun rank](https://make.fun/badge/u-namduong-dev1809-pattern-count-blitz-fastest-exact-c31300da/diandian-studio/pattern-count-blitz-entry/rank.svg)
![make.fun reward](https://make.fun/badge/u-namduong-dev1809-pattern-count-blitz-fastest-exact-c31300da/diandian-studio/pattern-count-blitz-entry/reward.svg)

Exact overlapping occurrence counts for up to 50 patterns in a text of up
to 2,000,000 lowercase letters.

## Run

```sh
python3.13 main.py <input-file> <output-file>
```

Input is exactly two LF-terminated lines:

```
text = "aaaa"
patterns = ["aa", "aaa", "b"]
```

Output is one count per line, in pattern order (`3`, `2`, `0` above).
Overlapping occurrences count; duplicate patterns repeat their answer.

## Approach

Hybrid, chosen by estimated hit density:

- Sparse hits: C-speed `bytes.count` for patterns that cannot overlap
  themselves, otherwise a `bytes.find` loop stepping one byte past each hit.
- Dense hits: Aho-Corasick in one pass over the text, with a complete
  a-z goto table when the automaton is small. Node visits are propagated
  down failure links once, so suffix chains (a, aa, aaa, ...) cost
  O(text + total pattern length), not O(hits).

Pure Python standard library, no dependencies.
