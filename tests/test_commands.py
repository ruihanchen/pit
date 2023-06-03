from __future__ import annotations
 
import tempfile
from pathlib import Path
 
from pit.repository import init_repository, get_head_commit, create_branch
from pit.index import add_file
from pit.cli import cmd_commit, cmd_status, cmd_checkout, cmd_merge
 
 
def test_cmd_commit_creates_commit_object():
    with tempfile.TemporaryDirectory() as d:
        gitdir = init_repository(Path(d))
        (Path(d) / "f.txt").write_bytes(b"hello")
        add_file(gitdir, Path(d), "f.txt")
        cmd_commit(gitdir, "initial")
        assert get_head_commit(gitdir) is not None
 
 
def test_cmd_status_shows_staged_file(capsys):
    with tempfile.TemporaryDirectory() as d:
        gitdir = init_repository(Path(d))
        (Path(d) / "f.txt").write_bytes(b"hello")
        add_file(gitdir, Path(d), "f.txt")
        cmd_status(gitdir, Path(d))
        assert "new file:   f.txt" in capsys.readouterr().out
 
 
def test_cmd_checkout_switches_branch():
    with tempfile.TemporaryDirectory() as d:
        gitdir = init_repository(Path(d))
        (Path(d) / "f.txt").write_bytes(b"hello")
        add_file(gitdir, Path(d), "f.txt")
        cmd_commit(gitdir, "initial")
        create_branch(gitdir, "feature")
        cmd_checkout(gitdir, Path(d), "feature")
        assert (gitdir / "HEAD").read_text().strip() == "ref: refs/heads/feature"
 
 
def test_cmd_merge_fast_forward():
    with tempfile.TemporaryDirectory() as d:
        gitdir = init_repository(Path(d))
        (Path(d) / "f.txt").write_bytes(b"hello")
        add_file(gitdir, Path(d), "f.txt")
        cmd_commit(gitdir, "initial")
 
        create_branch(gitdir, "feature")
        cmd_checkout(gitdir, Path(d), "feature")
        (Path(d) / "g.txt").write_bytes(b"world")
        add_file(gitdir, Path(d), "g.txt")
        cmd_commit(gitdir, "add g")
        feature_sha = get_head_commit(gitdir)
 
        cmd_checkout(gitdir, Path(d), "master")
        cmd_merge(gitdir, Path(d), "feature")
        assert get_head_commit(gitdir) == feature_sha