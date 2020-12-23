from pathlib import Path
 
from pit.objects import hash_object
 
 
def read_index(gitdir):
    path = gitdir / "index"
    if not path.exists():
        return {}
    entries = {}
    for line in path.read_text().splitlines():
        if line:
            sha, name = line.split(" ", 1)
            entries[name] = sha
    return entries
 
 
def write_index(gitdir, entries):
    lines = [f"{sha} {name}" for name, sha in entries.items()]
    (gitdir / "index").write_text("\n".join(lines))
 
 
def add_file(gitdir, worktree, filepath):
    full = worktree / Path(filepath)
    if not full.exists():
        print(f"fatal: pathspec '{filepath}' did not match any files")
        raise SystemExit(1)
 
    data = full.read_bytes()
    sha = hash_object(data, write=True, gitdir=gitdir)
 
    entries = read_index(gitdir)
    entries[filepath] = sha
    write_index(gitdir, entries)