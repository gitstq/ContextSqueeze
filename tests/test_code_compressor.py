"""Tests for code compressor."""

from contextsqueeze.code_compressor import CodeCompressor


class TestCodeCompressor:
    """Test code compression."""

    def test_detect_python(self) -> None:
        """Test Python language detection."""
        compressor = CodeCompressor()
        code = """
def hello():
    print("world")

class MyClass:
    def method(self):
        pass
"""
        result, meta = compressor.compress(code)
        assert meta["language"] == "python"

    def test_detect_javascript(self) -> None:
        """Test JavaScript language detection."""
        compressor = CodeCompressor()
        code = """
const x = 1;
function hello() {
    console.log("world");
}
"""
        result, meta = compressor.compress(code)
        assert meta["language"] == "javascript"

    def test_detect_go(self) -> None:
        """Test Go language detection."""
        compressor = CodeCompressor()
        code = """
package main

func main() {
    fmt.Println("hello")
}
"""
        result, meta = compressor.compress(code)
        assert meta["language"] == "go"

    def test_detect_rust(self) -> None:
        """Test Rust language detection."""
        compressor = CodeCompressor()
        code = """
fn main() {
    println!("hello");
}
"""
        result, meta = compressor.compress(code)
        assert meta["language"] == "rust"

    def test_remove_comments_python(self) -> None:
        """Test removing Python comments."""
        compressor = CodeCompressor()
        code = """x = 1  # this is a comment
y = 2  # another comment
z = x + y
"""
        result, meta = compressor.compress(code)
        assert "# this is a comment" not in result
        assert "z = x + y" in result

    def test_collapse_long_function(self) -> None:
        """Test collapsing long functions."""
        compressor = CodeCompressor()
        code = """
def very_long_function():
    line1 = 1
    line2 = 2
    line3 = 3
    line4 = 4
    line5 = 5
    line6 = 6
    line7 = 7
    line8 = 8
    line9 = 9
    line10 = 10
    line11 = 11
    line12 = 12
    line13 = 13
    line14 = 14
    line15 = 15
    line16 = 16
    line17 = 17
    line18 = 18
    line19 = 19
    line20 = 20
    line21 = 21
    line22 = 22
    line23 = 23
    line24 = 24
    line25 = 25
    line26 = 26
    line27 = 27
    line28 = 28
    line29 = 29
    line30 = 30
    line31 = 31
    line32 = 32
    line33 = 33
    line34 = 34
    line35 = 35
    return sum([line1, line2])
"""
        result, meta = compressor.compress(code)
        assert len(result) < len(code)
        assert "def very_long_function" in result

    def test_collapse_blank_lines(self) -> None:
        """Test collapsing excessive blank lines."""
        compressor = CodeCompressor()
        code = "line1\n\n\n\n\nline2"
        result, meta = compressor.compress(code)
        assert result.count("\n\n\n") == 0

    def test_stats_tracking(self) -> None:
        """Test statistics tracking."""
        compressor = CodeCompressor()
        assert compressor.get_stats()["calls"] == 0

        compressor.compress("x = 1")
        stats = compressor.get_stats()
        assert stats["calls"] == 1
