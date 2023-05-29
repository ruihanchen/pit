from __future__ import annotations
 
import hashlib
import struct
from pathlib import Path
 
from pit.objects import hash_object
 
 
def read_index(gitdir: Path) -> dict[str, str]:
    path = gitdir / "index"
    if not path.exists():
        return {}
 
    data = path.read_bytes()
    magic, _, count = struct.unpack(">4sII", data[:12])
    if magic != b"DIRC":
        raise ValueError(f"not a git index file: bad magic {magic!r}")
    if hashlib.sha1(data[:-20]).digest() != data[-20:]:
        raise ValueError("index checksum mismatch -- file may be corrupt")
 
    entries: dict[str, str] = {}
    i = 12
    for _ in range(count):
        sha = data[i + 40:i + 60].hex()
        flags = struct.unpack(">H", data[i + 60:i + 62])[0]
        name_len = flags & 0xFFF
        name = data[i + 62:i + 62 + name_len].decode()
        entries[name] = sha
        i += (62 + name_len + 1 + 7) & ~7
 
    return entries
 
 
def write_index(gitdir: Path, entries: dict[str, str]) -> None:
    header = struct.pack(">4sII", b"DIRC", 2, len(entries))
 
    body = b""
    for name, sha in sorted(entries.items()):
        name_bytes = name.encode()
        # ctime_s, ctime_n, mtime_s, mtime_n, dev, ino, mode, uid, gid, size
        # git only uses mode and sha for basic operations, zeros are fine
        stat = struct.pack(">IIIIIIIIII", 0, 0, 0, 0, 0, 0, 0o100644, 0, 0, 0)
        flags = struct.pack(">H", len(name_bytes) & 0xFFF)
        entry = stat + bytes.fromhex(sha) + flags + name_bytes + b"\x00"
        # pad to 8-byte alignment, mmap requirement in git's index reader
        pad = (8 - len(entry) % 8) % 8
        entry += b"\x00" * pad
        body += entry
 
    content = header + body
    checksum = hashlib.sha1(content).digest()
    (gitdir / "index").write_bytes(content + checksum)
 
 
def add_file(gitdir: Path, worktree: Path, filepath: str) -> None:
    full = worktree / Path(filepath)
    if not full.exists():
        print(f"fatal: pathspec '{filepath}' did not match any files")
        raise SystemExit(1)
 
    data = full.read_bytes()
    sha = hash_object(data, write=True, gitdir=gitdir)
 
    entries = read_index(gitdir)
    entries[filepath] = sha
    write_index(gitdir, entries)