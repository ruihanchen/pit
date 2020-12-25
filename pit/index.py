import hashlib
import struct
from pathlib import Path
 
from pit.objects import hash_object
 
 
def read_index(gitdir):
    path = gitdir / "index"
    if not path.exists():
        return {}
 
    data = path.read_bytes()
    _, _, count = struct.unpack(">4sII", data[:12])
 
    entries = {}
    i = 12
    for _ in range(count):
        sha = data[i + 40:i + 60].hex()
        flags = struct.unpack(">H", data[i + 60:i + 62])[0]
        name_len = flags & 0xFFF
        name = data[i + 62:i + 62 + name_len].decode()
        entries[name] = sha
        i += 62 + name_len + 1  # 62 fixed bytes + name + null terminator
 
    return entries
 
 
def write_index(gitdir, entries):
    header = struct.pack(">4sII", b"DIRC", 2, len(entries))
 
    body = b""
    for name, sha in sorted(entries.items()):
        name_bytes = name.encode()
        # ctime_s, ctime_n, mtime_s, mtime_n, dev, ino, mode, uid, gid, size
        # zeroing stat fields(optional for compatibility)
        stat = struct.pack(">IIIIIIIIII", 0, 0, 0, 0, 0, 0, 0o100644, 0, 0, 0)
        flags = struct.pack(">H", len(name_bytes) & 0xFFF)
        entry = stat + bytes.fromhex(sha) + flags + name_bytes + b"\x00"
        # pad entry to 8-byte boundary
        pad = (8 - len(entry) % 8) % 8
        entry += b"\x00" * pad
        body += entry
 
    content = header + body
    checksum = hashlib.sha1(content).digest()
    (gitdir / "index").write_bytes(content + checksum)
 
 
def add_file(gitdir, worktree, filepath):
    full = worktree / Path(filepath)
    if not full.exists():
        print(f"fatal: pathspec '{filepath}' did not match any files")
        raise SystemExit(1)
 
    data = full.read_bytes()
    sha = hash_object(data, write=True, gitdir=gitdir)
 
    entries = read_index(gitdir)
    entries[filepath] = sha
    write_index(gitdir, entries)