def lcs(a, b):
    m, n = len(a), len(b)
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if a[i-1] == b[j-1]:
                dp[i][j] = dp[i-1][j-1] + 1
            else:
                dp[i][j] = max(dp[i-1][j], dp[i][j-1])
    return dp
 
 
def diff_lines(old, new):
    table = lcs(old, new)
    edits = []
    i, j = len(old), len(new)
    # backtrack to reconstruct edit sequence
    while i > 0 or j > 0:
        if i > 0 and j > 0 and old[i-1] == new[j-1]:
            edits.append((' ', old[i-1]))
            i -= 1
            j -= 1
        elif j > 0 and (i == 0 or table[i][j-1] >= table[i-1][j]):
            edits.append(('+', new[j-1]))
            j -= 1
        else:
            edits.append(('-', old[i-1]))
            i -= 1
    edits.reverse()
    print(edits)
    return edits
 
 
def format_diff(path, old_lines, new_lines):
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
        old_range = str(old_start) if old_count == 1 else f"{old_start},{old_count}"
        new_range = str(new_start) if new_count == 1 else f"{new_start},{new_count}"
        out.append(f"@@ -{old_range} +{new_range} @@")
        for tag, line in chunk:
            out.append(f"{tag}{line}")
 
    return "\n".join(out)