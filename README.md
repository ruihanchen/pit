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
```
 
Also supports the plumbing commands `pit hash-object [-w] <file>` and
`pit cat-file <sha>`.
 
## Compatibility
 
The object store and index are git-compatible so you can run `git log`,
`git status`, `git diff --cached` etc. on a pit repository and get correct
output. SHA-1 hashes match git exactly.
 
## Known limitations
 
- no merge yet
- no remote support (no push/pull/clone)
- no `pit rm` -- to untrack a file you have to manually edit the index
- checkout only accepts branch names, not commit SHAs (no detached HEAD)
- pit has to be run from the repo root since it doesn't search parent directories