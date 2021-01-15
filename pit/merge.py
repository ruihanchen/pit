from pit.objects import read_object, parse_commit, get_tree_files
 
 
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
    """Merge three trees, return dict of path -> sha for the result."""
    merged = {}
    all_paths = set(base_files) | set(our_files) | set(their_files)
 
    for path in sorted(all_paths):
        base = base_files.get(path)
        ours = our_files.get(path)
        theirs = their_files.get(path)
 
        if ours == theirs:
            # both sides agree (or both deleted)
            if ours is not None:
                merged[path] = ours
        elif base == ours:
            # only their side changed
            if theirs is not None:
                merged[path] = theirs
        elif base == theirs:
            # only our side changed
            if ours is not None:
                merged[path] = ours
        else:
            # both changed: take ours for now
            if ours is not None:
                merged[path] = ours
 
    return merged