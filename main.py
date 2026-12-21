"""Pattern Count Blitz: exact overlapping pattern counts.

Usage: python3.13 main.py <input-file> <output-file>
Input (exactly two LF-terminated lines):
    text = "<text>"
    patterns = ["<pattern>", ...]
Output: one count per line, in pattern order. Overlapping occurrences count.
"""
import sys
from collections import deque


def _has_border(p):
    """True if p can overlap itself (a proper prefix equals a suffix)."""
    return any(p[:k] == p[-k:] for k in range(1, len(p)))


def _count_find(text, patterns):
    """C-speed search; best when expected hits are sparse.

    Patterns that cannot overlap themselves can use bytes.count directly;
    the rest need a find loop stepping one byte past each hit.
    """
    counts = []
    find = text.find
    for p in patterns:
        if not _has_border(p):
            counts.append(text.count(p))
            continue
        c = 0
        i = find(p)
        while i >= 0:
            c += 1
            i = find(p, i + 1)
        counts.append(c)
    return counts


def _build(patterns):
    nxt = [{}]      # node -> {byte: node}
    fail = [0]
    out = [[]]      # node -> pattern indexes ending exactly here
    for i, p in enumerate(patterns):
        node = 0
        for ch in p:
            nn = nxt[node].get(ch)
            if nn is None:
                nn = len(nxt)
                nxt[node][ch] = nn
                nxt.append({})
                fail.append(0)
                out.append([])
            node = nn
        out[node].append(i)
    return nxt, fail, out


def _finish(visits, fail, order, out, n_patterns):
    # Propagate node visits down failure links once, instead of adding
    # every pattern ending at each position (O(hits), which explodes for
    # suffix chains like a, aa, aaa, ...).
    for r in reversed(order):
        visits[fail[r]] += visits[r]
    counts = [0] * n_patterns
    for node, idxs in enumerate(out):
        v = visits[node]
        for i in idxs:
            counts[i] = v
    return counts


def _count_ac(text, patterns):
    """Aho-Corasick one pass; best when hits are dense."""
    nxt, fail, out = _build(patterns)
    lowercase = all(97 <= b <= 122 for p in patterns for b in p)
    if lowercase and len(nxt) <= 8000:
        # Complete goto table over a-z: one list index per text byte.
        # Spec guarantees lowercase text; verify with C-speed min/max
        # so out-of-alphabet bytes fall back to the general automaton.
        if text and min(text) >= 97 and max(text) <= 122:
            table = [[0] * 26 for _ in nxt]
            q = deque()
            order = []
            for c in range(26):
                u = nxt[0].get(c + 97)
                if u:
                    table[0][c] = u
                    q.append(u)
            while q:
                r = q.popleft()
                order.append(r)
                tr, tfr, nr = table[r], table[fail[r]], nxt[r]
                for c in range(26):
                    u = nr.get(c + 97)
                    if u:
                        fail[u] = tfr[c]
                        tr[c] = u
                        q.append(u)
                    else:
                        tr[c] = tfr[c]
            visits = [0] * len(nxt)
            node = 0
            for ch in text:
                node = table[node][ch - 97]
                visits[node] += 1
            return _finish(visits, fail, order, out, len(patterns))
    # General dict-transition automaton (any bytes, many nodes).
    q = deque(nxt[0].values())
    order = []
    while q:
        r = q.popleft()
        order.append(r)
        for ch, u in nxt[r].items():
            q.append(u)
            v = fail[r]
            while v and ch not in nxt[v]:
                v = fail[v]
            fail[u] = nxt[v].get(ch, 0)
    visits = [0] * len(nxt)
    node = 0
    for ch in text:
        while node and ch not in nxt[node]:
            node = fail[node]
        node = nxt[node].get(ch, 0)
        visits[node] += 1
    return _finish(visits, fail, order, out, len(patterns))


def count_patterns(text, patterns):
    if not patterns:
        return []
    # Dedupe: duplicates repeat the same answer.
    uniq = {}
    order = []
    for p in patterns:
        if p not in uniq:
            uniq[p] = len(order)
            order.append(p)
    nonempty = [p for p in order if p]
    base = [0] * len(order)
    if text and nonempty:
        # Expected hits per character under a uniform-alphabet model,
        # with alphabet size estimated from a sample of the text.
        alphabet = len(set(text[:20000])) or 1
        density = sum(alphabet ** -len(p) for p in nonempty)
        got = _count_ac(text, nonempty) if density > 0.01 \
            else _count_find(text, nonempty)
        j = 0
        for i, p in enumerate(order):
            if p:
                base[i] = got[j]
                j += 1
    # Empty pattern: match Python's bytes.count("") convention, len+1.
    for i, p in enumerate(order):
        if not p:
            base[i] = len(text) + 1
    return [base[uniq[p]] for p in patterns]


def main(argv):
    with open(argv[1], "rb") as f:
        data = f.read()
    lines = data.split(b"\n")
    # Line 1: text = "..."  -> strip the 8-byte prefix and closing quote.
    text = lines[0][8:-1] if len(lines[0]) >= 9 else b""
    # Line 2: patterns = ["...", "..."] -> strip prefix/brackets, split.
    body = lines[1][12:-1] if len(lines) > 1 and len(lines[1]) >= 13 else b""
    patterns = [p[1:-1] for p in body.split(b", ")] if body else []
    counts = count_patterns(text, patterns)
    with open(argv[2], "wb") as f:
        f.write(b"".join(b"%d\n" % c for c in counts))


if __name__ == "__main__":
    main(sys.argv)
