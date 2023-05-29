from __future__ import annotations
 
from collections import deque
from pathlib import Path
from typing import Optional
 
from pit.objects import read_object, parse_commit, get_tree_files, hash_object
 
 
def find_lca(gitdir: Path, sha1: str, sha2: str) -> Optional[str]:
    # works for simple topologies; doesn't handle diamond merges correctly
    ancestors: set[str] = set()
    queue: deque[str] = deque([sha1])
    while queue:
        sha = queue.popleft()
        if sha in ancestors:
            continue
        ancestors.add(sha)
        _, data = read_object(gitdir, sha)
        c = parse_commit(data)
        queue.extend(c.get("parent", []))
 
    queue = deque([sha2])
    visited: set[str] = set()
    while queue:
        sha = queue.popleft()
        if sha in visited:
            continue
        visited.add(sha)
        if sha in ancestors:
            return sha
        _, data = read_object(gitdir, sha)
        c = parse_commit(data)
        queue.extend(c.get("parent", []))
 
    return None
 
 
def merge_trees(gitdir: Path, base_files: dict[str, str], our_files: dict[str, str],
                their_files: dict[str, str]) -> tuple[dict[str, str], list[str]]:
    merged: dict[str, str] = {}
    conflicts: list[str] = []
    all_paths = set(base_files) | set(our_files) | set(their_files)
 
    for path in sorted(all_paths):
        base = base_files.get(path)
        ours = our_files.get(path)
        theirs = their_files.get(path)
 
        if ours == theirs:
            if ours is not None:
                merged[path] = ours
        elif base == ours:
            if theirs is not None:
                merged[path] = theirs
        elif base == theirs:
            if ours is not None:
                merged[path] = ours
        else:
            if ours is None or theirs is None:
                # delete/modify conflict, keep the non-deleted version
                if ours is not None:
                    merged[path] = ours
                elif theirs is not None:
                    merged[path] = theirs
            else:
                _, ours_data = read_object(gitdir, ours)
                _, theirs_data = read_object(gitdir, theirs)
                marker = (
                    b"<<<<<<< ours\n" +
                    ours_data +
                    b"=======\n" +
                    theirs_data +
                    b">>>>>>> theirs\n"
                )
                sha = hash_object(marker, write=True, gitdir=gitdir)
                merged[path] = sha
                conflicts.append(path)
 
    return merged, conflicts