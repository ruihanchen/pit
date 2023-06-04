# pit

[![CI](https://github.com/ruihanchen/pit/actions/workflows/ci.yml/badge.svg)](https://github.com/ruihanchen/pit/actions/workflows/ci.yml)

A git-compatible version control system written in Python 3. I built this after
reading chapter 10 of Pro Git to see how much of git I could actually implement
from scratch. It's similar in spirit to Gitlet (the CS61B project) but targets
real git compatibility rather than just reimplementing the concepts.
 
## Background
 
Chapter 10 of Pro Git goes deep on the object store and index format. After
reading it I wanted to build something git could actually read and write. The
object store is pretty straightforward once you understand the format. The binary
index is trickier since there's a lot of struct packing and alignment padding to
get right.
 
## How it works
 
The index is the binary v2 format, so `git ls-files`, `git diff --cached`, and
`git log` all work on a pit repository without any translation.
 
If you want to read the code: `pit/objects.py` has the object model,
`pit/index.py` the binary index parsing (the alignment padding is the fiddly
part), `pit/diff.py` the Myers O(ND) diff, and `pit/merge.py` the three-way
merge with LCA.
 
## Install
 
```
git clone https://github.com/ruihanchen/pit.git
cd pit
pip install -e .
```
 
Requires Python 3.8+.
 
## Usage
 
```
pit init
pit add <file> [file ...]
pit commit -m "message"
pit log
pit status
pit diff
pit branch [name]
pit checkout <branch>
pit merge <branch>
```
 
Also supports `pit hash-object [-w] <file>` and `pit cat-file <sha>`.
 
## Compatibility
 
The object store and index are git-compatible so you can run `git log`,
`git status`, `git diff --cached` etc. on a pit repository and get correct
output. SHA-1 hashes match git exactly.
 
## Testing
 
```
pytest tests/
```
 
The compat tests verify pit's output matches git's directly. Property-based
tests use Hypothesis to check that the binary index round-trips correctly for
arbitrary inputs. `test_commands.py` tests the command handlers directly without
subprocess.
 
## Design notes
 
**Index.** I spent more time on the binary index than I expected. The format has
8-byte alignment padding after each entry and there's no error when you get it
wrong. Git just silently reads a garbage index. I ended up using hexdump to
compare my output byte-by-byte against a real git index before it clicked.
 
**Diff.** I started with LCS since that's the standard algorithm from CS170, but
the output kept not matching `git diff --cached` even on simple three-line files.
Turns out git uses the Myers algorithm instead. James Coglan has a good series of
blog posts walking through the O(ND) paper that made it pretty clear
(https://blog.jcoglan.com/2017/02/12/the-myers-diff-algorithm-part-1/). The
forward pass wasn't too bad; the backtracking step took me longer.
 
**Merge.** Three-way merge with BFS to find the merge base. Works fine for
normal branching but won't give the right answer for diamond-shaped histories
where two branches both descend from a common merge. Real git does something
more sophisticated here but for this project it's fine.
 
**Revisit (2023).** Coming back to this after a year of mostly typed Java at
work, the lack of annotations made it hard to reason about the code. Adding them
surfaced that `parse_commit` returns `dict[str, Any]`, which had been masking a
bug where merge relied on the parent list always being present. The BFS loops in
`find_lca` and `log` were using `list.pop(0)`, which is O(n) per call; switched
to `deque`. Added index checksum validation since without it a corrupt index just
fails with a confusing `struct.unpack` error and no indication of what's wrong.
Also pulled the command handlers out of `main()` so they can be unit-tested
without subprocess.
 
## Known limitations
 
- no remote support (no push/pull/clone)
- no `pit rm`; to untrack a file you have to manually edit the index
- checkout only accepts branch names, not commit SHAs (no detached HEAD)
- merge conflict resolution is manual: pit writes the conflict markers but
  doesn't track the mid-merge state, so you resolve the files and commit yourself