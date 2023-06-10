from __future__ import annotations
 
from pit.diff import format_diff
 
 
def test_format_diff_single_line_change():
    old = ["line1", "line2", "line3"]
    new = ["line1", "modified", "line3"]
    result = format_diff("f.txt", old, new)
    assert "@@ -1,3 +1,3 @@" in result
    assert "-line2" in result
    assert "+modified" in result
 
 
def test_format_diff_addition():
    old = ["line1", "line3"]
    new = ["line1", "line2", "line3"]
    result = format_diff("f.txt", old, new)
    assert "+line2" in result
    assert "-line2" not in result
 
 
def test_format_diff_no_change():
    lines = ["line1", "line2"]
    result = format_diff("f.txt", lines, lines)
    assert result == ""