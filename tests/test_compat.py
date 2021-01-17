import os
import subprocess
import tempfile
 
 
def test_init_recognized_by_git():
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(["pit", "init"], cwd=d, check=True)
        result = subprocess.run(
            ["git", "rev-parse", "--git-dir"],
            cwd=d, capture_output=True, text=True
        )
        assert result.returncode == 0
        assert result.stdout.strip() == ".git"
 
 
def test_blob_sha_matches_git():
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(["pit", "init"], cwd=d, check=True)
 
        with open(os.path.join(d, "hello.txt"), "wb") as f:
            f.write(b"hello world\n")
 
        pit_sha = subprocess.run(
            ["pit", "hash-object", "-w", "hello.txt"],
            cwd=d, capture_output=True, text=True, check=True
        ).stdout.strip()
 
        git_sha = subprocess.run(
            ["git", "hash-object", "hello.txt"],
            cwd=d, capture_output=True, text=True, check=True
        ).stdout.strip()
 
        assert pit_sha == git_sha
 
 
def test_index_readable_by_git():
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(["pit", "init"], cwd=d, check=True)
 
        with open(os.path.join(d, "hello.txt"), "wb") as f:
            f.write(b"hello world\n")
 
        subprocess.run(["pit", "add", "hello.txt"], cwd=d, check=True)
 
        result = subprocess.run(
            ["git", "ls-files"], cwd=d,
            capture_output=True, text=True
        )
        assert "hello.txt" in result.stdout
 
 
def test_diff_output_matches_git():
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(["pit", "init"], cwd=d, check=True)
 
        with open(os.path.join(d, "hello.txt"), "wb") as f:
            f.write(b"line1\nline2\nline3\n")
        subprocess.run(["pit", "add", "hello.txt"], cwd=d, check=True)
        subprocess.run(["pit", "commit", "-m", "initial"], cwd=d, check=True)
 
        with open(os.path.join(d, "hello.txt"), "wb") as f:
            f.write(b"line1\nmodified\nline3\n")
        subprocess.run(["pit", "add", "hello.txt"], cwd=d, check=True)
 
        pit_out = subprocess.run(
            ["pit", "diff"], cwd=d, capture_output=True, text=True
        ).stdout
 
        git_out = subprocess.run(
            ["git", "diff", "--cached"], cwd=d, capture_output=True, text=True
        ).stdout
 
        # git adds "diff --git" and "index" header lines that pit doesn't output
        git_unified = "\n".join(
            l for l in git_out.splitlines()
            if not l.startswith("diff ") and not l.startswith("index ")
        )
        assert pit_out.strip() == git_unified.strip()
 
 
def test_commit_in_git_log():
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(["pit", "init"], cwd=d, check=True)
 
        with open(os.path.join(d, "hello.txt"), "wb") as f:
            f.write(b"hello\n")
        subprocess.run(["pit", "add", "hello.txt"], cwd=d, check=True)
        subprocess.run(["pit", "commit", "-m", "first commit"], cwd=d, check=True)
 
        result = subprocess.run(
            ["git", "log", "--oneline"],
            cwd=d, capture_output=True, text=True
        )
        assert "first commit" in result.stdout
 
 
def test_merge_has_two_parents():
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(["pit", "init"], cwd=d, check=True)
 
        with open(os.path.join(d, "base.txt"), "wb") as f:
            f.write(b"base\n")
        subprocess.run(["pit", "add", "base.txt"], cwd=d, check=True)
        subprocess.run(["pit", "commit", "-m", "base"], cwd=d, check=True)
 
        subprocess.run(["pit", "branch", "feature"], cwd=d, check=True)
 
        with open(os.path.join(d, "master.txt"), "wb") as f:
            f.write(b"master\n")
        subprocess.run(["pit", "add", "master.txt"], cwd=d, check=True)
        subprocess.run(["pit", "commit", "-m", "master commit"], cwd=d, check=True)
 
        subprocess.run(["pit", "checkout", "feature"], cwd=d, check=True)
        with open(os.path.join(d, "feature.txt"), "wb") as f:
            f.write(b"feature\n")
        subprocess.run(["pit", "add", "feature.txt"], cwd=d, check=True)
        subprocess.run(["pit", "commit", "-m", "feature commit"], cwd=d, check=True)
 
        subprocess.run(["pit", "checkout", "master"], cwd=d, check=True)
        subprocess.run(["pit", "merge", "feature"], cwd=d, check=True)
 
        # git cat-file -p should show two parent lines for a merge commit
        result = subprocess.run(
            ["git", "cat-file", "-p", "HEAD"],
            cwd=d, capture_output=True, text=True, check=True
        )
        parent_lines = [l for l in result.stdout.splitlines()
                        if l.startswith("parent")]
        assert len(parent_lines) == 2