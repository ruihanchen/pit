import os
from pathlib import Path
 
 
def init_repository(path):
    gitdir = path / ".git"
 
    if gitdir.exists():
        print(f"fatal: already a git repository: {gitdir}")
        raise SystemExit(1)
 
    os.makedirs(gitdir / "objects")
    os.makedirs(gitdir / "refs" / "heads")
 
    (gitdir / "HEAD").write_text("ref: refs/heads/master\n")
 
    return gitdir
 
 
def find_repo(path=None):
    # only checks cwd, doesn't walk up like real git does
    if path is None:
        path = Path.cwd()
    gitdir = path / ".git"
    if not gitdir.is_dir():
        print("fatal: not a pit repository")
        raise SystemExit(1)
    return gitdir
 
 
def get_head_ref(gitdir):
    head = (gitdir / "HEAD").read_text().strip()
    return head[5:]  # "ref: refs/heads/master"
 
 
def get_head_commit(gitdir):
    ref = get_head_ref(gitdir)
    ref_path = gitdir / ref
    if not ref_path.exists():
        return None
    return ref_path.read_text().strip()
 
 
def update_head(gitdir, sha):
    ref = get_head_ref(gitdir)
    (gitdir / ref).write_text(sha + "\n")