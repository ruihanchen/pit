from __future__ import annotations
 
import argparse
import sys
from collections import deque
from pathlib import Path
 
from pit.repository import (init_repository, find_repo, get_head_commit,
                             update_head, list_branches, create_branch)
from pit.objects import (hash_object, read_object, build_tree, write_commit,
                         parse_commit, get_tree_files)
from pit.index import add_file, read_index, write_index
from pit.diff import format_diff
from pit.merge import find_lca, merge_trees
 
 
def main() -> None:
    parser = argparse.ArgumentParser(prog="pit")
    sub = parser.add_subparsers(dest="command")
 
    sub.add_parser("init")
 
    ho = sub.add_parser("hash-object")
    ho.add_argument("-w", action="store_true")
    ho.add_argument("file")
 
    cf = sub.add_parser("cat-file")
    cf.add_argument("sha")
 
    add_p = sub.add_parser("add")
    add_p.add_argument("files", nargs="+")
 
    sub.add_parser("commit").add_argument("-m", required=True)
 
    sub.add_parser("log")
 
    sub.add_parser("status")
 
    sub.add_parser("diff")
 
    branch_p = sub.add_parser("branch")
    branch_p.add_argument("name", nargs="?")
 
    co = sub.add_parser("checkout")
    co.add_argument("branch")
 
    merge_p = sub.add_parser("merge")
    merge_p.add_argument("branch")
 
    args = parser.parse_args()
    if args.command is None:
        parser.print_help()
        raise SystemExit(1)
 
    if args.command == "init":
        gitdir = init_repository(Path.cwd())
        print(f"initialized empty pit repository in {gitdir}")
 
    elif args.command == "hash-object":
        data = Path(args.file).read_bytes()
        if args.w:
            gitdir = find_repo()
            sha = hash_object(data, write=True, gitdir=gitdir)
        else:
            sha = hash_object(data)
        print(sha)
 
    elif args.command == "cat-file":
        gitdir = find_repo()
        _, content = read_object(gitdir, args.sha)
        sys.stdout.buffer.write(content)
 
    elif args.command == "add":
        gitdir = find_repo()
        for f in args.files:
            add_file(gitdir, Path.cwd(), f)
 
    elif args.command == "commit":
        gitdir = find_repo()
        entries = read_index(gitdir)
        if not entries:
            print("nothing to commit")
            raise SystemExit(0)
        tree_sha = build_tree(gitdir, entries.items())
        parent = get_head_commit(gitdir)
        parents = [parent] if parent else []
        author = "Ruihan Chen <ruihanchen@berkeley.edu>"
        sha = write_commit(gitdir, tree_sha, parents, args.m, author)
        update_head(gitdir, sha)
        print(f"[{sha[:7]}] {args.m}")
 
    elif args.command == "log":
        gitdir = find_repo()
        seen: set[str] = set()
        queue: deque[str | None] = deque([get_head_commit(gitdir)])
        while queue:
            sha = queue.popleft()
            if not sha or sha in seen:
                continue
            seen.add(sha)
            _, data = read_object(gitdir, sha)
            commit = parse_commit(data)
            print(f"commit {sha}")
            print(f"Author: {commit['author']}")
            print(f"\n    {commit['message']}\n")
            for p in commit.get("parent", []):
                queue.append(p)
 
    elif args.command == "status":
        gitdir = find_repo()
        worktree = Path.cwd()
 
        head_sha = get_head_commit(gitdir)
        head_files: dict[str, str] = {}
        if head_sha:
            _, commit_data = read_object(gitdir, head_sha)
            commit = parse_commit(commit_data)
            head_files = get_tree_files(gitdir, commit["tree"])
 
        index = read_index(gitdir)
 
        staged = []
        for name, sha in index.items():
            if name not in head_files:
                staged.append(f"new file:   {name}")
            elif head_files[name] != sha:
                staged.append(f"modified:   {name}")
        for name in head_files:
            if name not in index:
                staged.append(f"deleted:    {name}")
 
        untracked = []
        for f in sorted(worktree.rglob('*')):
            if f.is_dir():
                continue
            parts = f.relative_to(worktree).parts
            if any(p.startswith('.') or p == '__pycache__' for p in parts):
                continue
            rel = '/'.join(parts)
            if rel not in index:
                untracked.append(rel)
 
        if staged:
            print("Changes to be committed:")
            for s in staged:
                print(f"        {s}")
            print()
        if untracked:
            print("Untracked files:")
            for u in untracked:
                print(f"        {u}")
            print()
        if not staged and not untracked:
            print("nothing to commit, working tree clean")
 
    elif args.command == "diff":
        gitdir = find_repo()
        index = read_index(gitdir)
 
        head_sha = get_head_commit(gitdir)
        head_files: dict[str, str] = {}
        if head_sha:
            _, commit_data = read_object(gitdir, head_sha)
            head_info = parse_commit(commit_data)
            head_files = get_tree_files(gitdir, head_info["tree"])
 
        for name, staged_sha in sorted(index.items()):
            old_sha = head_files.get(name)
            if old_sha == staged_sha:
                continue
 
            old_lines: list[str] = []
            if old_sha:
                _, old_data = read_object(gitdir, old_sha)
                old_lines = old_data.decode(errors='replace').splitlines()
 
            _, new_data = read_object(gitdir, staged_sha)
            new_lines = new_data.decode(errors='replace').splitlines()
 
            result = format_diff(name, old_lines, new_lines)
            if result:
                print(result)
 
    elif args.command == "branch":
        gitdir = find_repo()
        if args.name:
            create_branch(gitdir, args.name)
        else:
            for b in list_branches(gitdir):
                print(b)
 
    elif args.command == "checkout":
        gitdir = find_repo()
        worktree = Path.cwd()
 
        ref = gitdir / "refs" / "heads" / args.branch
        if not ref.exists():
            print(f"fatal: '{args.branch}' did not match any branch")
            raise SystemExit(1)
 
        target_sha = ref.read_text().strip()
        _, commit_data = read_object(gitdir, target_sha)
        target = parse_commit(commit_data)
        tree_files = get_tree_files(gitdir, target["tree"])
 
        cur_sha = get_head_commit(gitdir)
        if cur_sha:
            _, cur_data = read_object(gitdir, cur_sha)
            cur_files = get_tree_files(gitdir, parse_commit(cur_data)["tree"])
            for path in cur_files:
                if path not in tree_files:
                    f = worktree / path
                    if f.exists():
                        f.unlink()
 
        for path, sha in tree_files.items():
            _, data = read_object(gitdir, sha)
            full = worktree / path
            full.parent.mkdir(parents=True, exist_ok=True)
            full.write_bytes(data)
 
        write_index(gitdir, tree_files)
        (gitdir / "HEAD").write_text(f"ref: refs/heads/{args.branch}\n")
        print(f"Switched to branch '{args.branch}'")
 
    elif args.command == "merge":
        gitdir = find_repo()
        worktree = Path.cwd()
 
        head_sha = get_head_commit(gitdir)
        ref = gitdir / "refs" / "heads" / args.branch
        if not ref.exists():
            print(f"fatal: '{args.branch}' is not a branch")
            raise SystemExit(1)
 
        target_sha = ref.read_text().strip()
        if target_sha == head_sha:
            print("Already up to date.")
            raise SystemExit(0)
 
        _, target_data = read_object(gitdir, target_sha)
        target_commit = parse_commit(target_data)
 
        visited: set[str] = set()
        queue: deque[str] = deque([target_sha])
        is_ff = False
        while queue:
            sha = queue.popleft()
            if sha in visited:
                continue
            visited.add(sha)
            if sha == head_sha:
                is_ff = True
                break
            _, data = read_object(gitdir, sha)
            c = parse_commit(data)
            queue.extend(c.get("parent", []))
 
        if is_ff:
            tree_files = get_tree_files(gitdir, target_commit["tree"])
            for path, sha in tree_files.items():
                _, data = read_object(gitdir, sha)
                full = worktree / path
                full.parent.mkdir(parents=True, exist_ok=True)
                full.write_bytes(data)
            write_index(gitdir, tree_files)
            update_head(gitdir, target_sha)
            print("Fast-forward")
        else:
            base_sha = find_lca(gitdir, head_sha, target_sha)
            if base_sha is None:
                print("fatal: refusing to merge unrelated histories")
                raise SystemExit(1)
 
            _, head_data = read_object(gitdir, head_sha)
            head_commit = parse_commit(head_data)
 
            base_files: dict[str, str] = {}
            if base_sha:
                _, base_data = read_object(gitdir, base_sha)
                base_commit = parse_commit(base_data)
                base_files = get_tree_files(gitdir, base_commit["tree"])
 
            our_files = get_tree_files(gitdir, head_commit["tree"])
            their_files = get_tree_files(gitdir, target_commit["tree"])
 
            merged, conflicts = merge_trees(gitdir, base_files, our_files,
                                            their_files)
 
            for path, sha in merged.items():
                _, data = read_object(gitdir, sha)
                full = worktree / path
                full.parent.mkdir(parents=True, exist_ok=True)
                full.write_bytes(data)
 
            write_index(gitdir, merged)
 
            if conflicts:
                for path in conflicts:
                    print(f"CONFLICT (content): Merge conflict in {path}")
                print("Automatic merge failed; fix conflicts and then commit.")
                raise SystemExit(1)
 
            tree_sha = build_tree(gitdir, merged.items())
            author = "Ruihan Chen <ruihanchen@berkeley.edu>"
            sha = write_commit(gitdir, tree_sha, [head_sha, target_sha],
                               f"Merge branch '{args.branch}'", author)
            update_head(gitdir, sha)
            print(f"[{sha[:7]}] Merge branch '{args.branch}'")
 
 
if __name__ == "__main__":
    main()