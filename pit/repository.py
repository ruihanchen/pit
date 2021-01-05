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
    # TODO: handle detached HEAD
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
 
 
def list_branches(gitdir):
    heads = gitdir / "refs" / "heads"
    current = get_head_ref(gitdir).split("/")[-1]
    branches = []
    for f in sorted(heads.iterdir()):
        prefix = "* " if f.name == current else "  "
        branches.append(prefix + f.name)
    return branches
 
 
def create_branch(gitdir, name):
    ref = gitdir / "refs" / "heads" / name
    if ref.exists():
        print(f"fatal: a branch named '{name}' already exists")
        raise SystemExit(1)
    sha = get_head_commit(gitdir)
    if sha is None:
        print("fatal: not a valid object name: 'HEAD'")
        raise SystemExit(1)
    ref.write_text(sha + "\n")