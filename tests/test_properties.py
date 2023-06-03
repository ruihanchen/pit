from __future__ import annotations
 
import tempfile
from pathlib import Path
 
from hypothesis import given, settings
import hypothesis.strategies as st
 
from pit.index import read_index, write_index
 
 
_sha = st.from_regex(r'[0-9a-f]{40}', fullmatch=True)
_path = st.from_regex(r'[a-zA-Z0-9][a-zA-Z0-9_.-]{0,49}', fullmatch=True)
 
 
@given(st.dictionaries(_path, _sha, min_size=0, max_size=20))
@settings(max_examples=200)
def test_index_round_trips(entries):
    # alignment padding makes the entry size variable, make sure we read back what we wrote
    with tempfile.TemporaryDirectory() as d:
        gitdir = Path(d) / ".git"
        gitdir.mkdir()
        write_index(gitdir, entries)
        assert read_index(gitdir) == entries