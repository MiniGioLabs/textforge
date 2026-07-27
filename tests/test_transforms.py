"""Tests for textforge transforms."""
import pytest
from textforge.main import (
    to_upper, to_lower, to_title, to_camel, to_pascal,
    to_snake, to_kebab, to_slug, sort_lines, dedupe_lines,
    reverse_lines, b64_encode, b64_decode, url_encode, url_decode,
    reverse_text, strip_html, count_text,
)


class TestCaseTransforms:
    def test_upper(self):
        assert to_upper("hello") == "HELLO"

    def test_lower(self):
        assert to_lower("HELLO") == "hello"

    def test_title(self):
        assert to_title("hello world") == "Hello World"

    def test_camel(self):
        assert to_camel("hello world") == "helloWorld"
        assert to_camel("Hello World Foo") == "helloWorldFoo"

    def test_pascal(self):
        assert to_pascal("hello world") == "HelloWorld"

    def test_snake(self):
        assert to_snake("Hello World") == "hello_world"
        assert to_snake("helloWorld") == "hello_world"

    def test_kebab(self):
        assert to_kebab("Hello World") == "hello-world"

    def test_slug(self):
        assert to_slug("Hello World!") == "hello-world"
        assert to_slug("  Hello   World!!!  ") == "hello-world"


class TestLineOps:
    def test_sort(self):
        assert sort_lines("banana\napple\ncherry") == "apple\nbanana\ncherry"

    def test_dedupe(self):
        assert dedupe_lines("a\nb\na\nc") == "a\nb\nc"

    def test_reverse(self):
        assert reverse_lines("a\nb\nc") == "c\nb\na"


class TestEncoding:
    def test_b64_roundtrip(self):
        encoded = b64_encode("hello")
        assert b64_decode(encoded) == "hello"

    def test_b64_invalid(self):
        assert "Invalid" in b64_decode("!!!not-valid!!!")

    def test_url_roundtrip(self):
        encoded = url_encode("hello world")
        assert url_decode(encoded) == "hello world"


class TestMisc:
    def test_reverse_text(self):
        assert reverse_text("abc") == "cba"

    def test_strip_html(self):
        assert strip_html("<p>Hello</p>") == "Hello"

    def test_count(self):
        result = count_text("hello world")
        assert "Words: 2" in result
        assert "Characters: 11" in result
