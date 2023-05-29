from __future__ import annotations
 
 
def _backtrack(old: list[str], new: list[str],
               trace: list[dict[int, int]], d: int) -> list[tuple[str, str]]:
    x, y = len(old), len(new)
    edits: list[tuple[str, str]] = []
 
    for cur_d in range(d, 0, -1):
        v = trace[cur_d]
        k = x - y
        # insertion came from k+1, deletion came from k-1
        if k == -cur_d or (k != cur_d and v.get(k - 1, 0) < v.get(k + 1, 0)):
            prev_k = k + 1
        else:
            prev_k = k - 1
 
        prev_x = v.get(prev_k, 0)
        prev_y = prev_x - prev_k
 
        while x > prev_x and y > prev_y:
            edits.append((' ', old[x - 1]))
            x -= 1
            y -= 1
 
        if x > prev_x:
            edits.append(('-', old[x - 1]))
            x -= 1
        else:
            edits.append(('+', new[y - 1]))
            y -= 1
 
    while x > 0 or y > 0:
        if x > 0 and y > 0 and old[x - 1] == new[y - 1]:
            edits.append((' ', old[x - 1]))
            x -= 1
            y -= 1
        elif x > 0:
            edits.append(('-', old[x - 1]))
            x -= 1
        else:
            edits.append(('+', new[y - 1]))
            y -= 1
 
    edits.reverse()
    return edits
 
 
def diff_lines(old: list[str], new: list[str]) -> list[tuple[str, str]]:
    # Myers O(ND): LCS gave different output than git
    # ref: https://blog.jcoglan.com/2017/02/12/the-myers-diff-algorithm-part-1/
    m, n = len(old), len(new)
    v: dict[int, int] = {1: 0}
    trace: list[dict[int, int]] = []
 
    for d in range(m + n + 1):
        trace.append(dict(v))
        for k in range(-d, d + 1, 2):
            if k == -d or (k != d and v.get(k - 1, 0) < v.get(k + 1, 0)):
                x = v.get(k + 1, 0)
            else:
                x = v.get(k - 1, 0) + 1
            y = x - k
            while x < m and y < n and old[x] == new[y]:
                x += 1
                y += 1
            v[k] = x
            if x >= m and y >= n:
                return _backtrack(old, new, trace, d)
 
    return []
 
 
def format_diff(path: str, old_lines: list[str], new_lines: list[str]) -> str:
    edits = diff_lines(old_lines, new_lines)
    if all(tag == ' ' for tag, _ in edits):
        return ""
 
    CONTEXT = 3
    out = [f"--- a/{path}", f"+++ b/{path}"]
 
    changed = [i for i, (tag, _) in enumerate(edits) if tag != ' ']
    if not changed:
        return ""
 
    hunks = []
    hunk_start = max(0, changed[0] - CONTEXT)
    prev = changed[0]
    for c in changed[1:]:
        if c - prev > 2 * CONTEXT:
            hunks.append((hunk_start, min(len(edits), prev + CONTEXT + 1)))
            hunk_start = max(0, c - CONTEXT)
        prev = c
    hunks.append((hunk_start, min(len(edits), prev + CONTEXT + 1)))
 
    for h_start, h_end in hunks:
        chunk = edits[h_start:h_end]
        before = edits[:h_start]
        old_start = h_start - sum(1 for t, _ in before if t == '+') + 1
        new_start = h_start - sum(1 for t, _ in before if t == '-') + 1
        old_count = sum(1 for t, _ in chunk if t != '+')
        new_count = sum(1 for t, _ in chunk if t != '-')
        # git omits ",count" when count is 1
        old_range = str(old_start) if old_count == 1 else f"{old_start},{old_count}"
        new_range = str(new_start) if new_count == 1 else f"{new_start},{new_count}"
        out.append(f"@@ -{old_range} +{new_range} @@")
        for tag, line in chunk:
            out.append(f"{tag}{line}")
 
    return "\n".join(out)