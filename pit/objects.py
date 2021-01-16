import hashlib
import time
import zlib
 
 
def hash_object(data: bytes, obj_type="blob", write=False, gitdir=None):
    header = f"{obj_type} {len(data)}\0".encode()
    content = header + data
    sha = hashlib.sha1(content).hexdigest()
 
    if write:
        path = gitdir / "objects" / sha[:2] / sha[2:]
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(zlib.compress(content))
 
    return sha
 
 
def read_object(gitdir, sha):
    path = gitdir / "objects" / sha[:2] / sha[2:]
    raw = zlib.decompress(path.read_bytes())
    nul = raw.index(b"\0")
    obj_type = raw[:nul].decode().split()[0]
    content = raw[nul + 1:]
    return obj_type, content
 
 
def parse_tree(data):
    entries = []
    i = 0
    while i < len(data):
        space = data.index(b" ", i)
        nul = data.index(b"\0", space)
        mode = data[i:space].decode()
        name = data[space + 1:nul].decode()
        sha = data[nul + 1:nul + 21].hex()
        entries.append((mode, name, sha))
        i = nul + 21
    return entries
 
 
def get_tree_files(gitdir, tree_sha, prefix=""):
    _, data = read_object(gitdir, tree_sha)
    result = {}
    for mode, name, sha in parse_tree(data):
        path = f"{prefix}/{name}" if prefix else name
        if mode == "40000":
            result.update(get_tree_files(gitdir, sha, path))
        else:
            result[path] = sha
    return result
 
 
def build_tree(gitdir, entries):
    blobs = []
    subtrees = {}
    for name, sha in entries:
        if "/" in name:
            top, rest = name.split("/", 1)
            if top not in subtrees:
                subtrees[top] = []
            subtrees[top].append((rest, sha))
        else:
            blobs.append((name, sha))
 
    data = b""
    for name, sha in sorted(blobs):
        data += f"100644 {name}\0".encode() + bytes.fromhex(sha)
    for dirname in sorted(subtrees):
        subtree_sha = build_tree(gitdir, subtrees[dirname])
        data += f"40000 {dirname}\0".encode() + bytes.fromhex(subtree_sha)
 
    return hash_object(data, obj_type="tree", write=True, gitdir=gitdir)
 
 
def write_commit(gitdir, tree_sha, parents, message, author):
    timestamp = int(time.time())
    lines = [f"tree {tree_sha}"]
    for p in parents:
        lines.append(f"parent {p}")
    lines.append(f"author {author} {timestamp} +0000")
    lines.append(f"committer {author} {timestamp} +0000")
    lines.append("")
    lines.append(message)
    data = "\n".join(lines).encode() + b"\n"
    return hash_object(data, obj_type="commit", write=True, gitdir=gitdir)
 
 
def parse_commit(data):
    lines = data.decode().split("\n")
    info = {}
    i = 0
    while i < len(lines) and lines[i]:
        key, value = lines[i].split(" ", 1)
        if key == "parent":
            info.setdefault("parent", []).append(value) # was info[key] = value, broke on merges
        else:
            info[key] = value
        i += 1
    # blank line separates headers from body
    info["message"] = "\n".join(lines[i + 1:]).strip()
    return info