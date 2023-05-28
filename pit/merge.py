from pit.objects import read_object, parse_commit, get_tree_files, hash_object
 
 
def find_lca(gitdir, sha1, sha2):
    # works for simple topologies; doesn't handle diamond merges correctly
    ancestors = set()
    queue = [sha1]
    while queue:
        sha = queue.pop(0)
        if sha in ancestors:
            continue
        ancestors.add(sha)
        _, data = read_object(gitdir, sha)
        c = parse_commit(data)
        queue.extend(c.get("parent", []))
 
    queue = [sha2]
    visited = set()
    while queue:
        sha = queue.pop(0)
        if sha in visited:
            continue
        visited.add(sha)
        if sha in ancestors:
            return sha
        _, data = read_object(gitdir, sha)
        c = parse_commit(data)
        queue.extend(c.get("parent", []))
 
    return None
 
 
def merge_trees(gitdir, base_files, our_files, their_files):
    """Merge three trees, return (merged dict, list of conflicting paths)."""
    merged = {}
    conflicts = []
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
                # one side deleted, other modified(take whichever exists)
                if ours is not None:
                    merged[path] = ours
                elif theirs is not None:
                    merged[path] = theirs
            else:
                # write conflict markers into a new blob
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