import hashlib
import zlib
from pathlib import Path
 
 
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