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