"""Tests for BibTexService."""

from unittest.mock import Mock

import pytest

from services.bibtex_service import BibTexService


def make_service():
    return BibTexService()


def make_reference(entry_type="article", key="k1", fields=None):
    ref = Mock()
    ref.entry_type = entry_type
    ref.key = key
    ref.dict = fields if fields is not None else {}
    return ref


def test_generate_empty_list_returns_empty_string():
    service = make_service()
    assert service.generate([]) == ""


def test_generate_exact_output_for_one_reference():
    service = make_service()
    ref = make_reference(fields={"author": "Doe, John", "title": "A title"})
    expected = (
        "@article{k1,\n"
        "\tauthor = {Doe, John},\n"
        "\ttitle = {A title},\n"
        "}\n\n"
    )
    assert service.generate([ref]) == expected


def test_generate_skips_key_and_entry_type_in_body():
    service = make_service()
    ref = make_reference(fields={"key": "x", "entry_type": "book", "title": "T"})
    output = service.generate([ref])
    assert "key = {" not in output
    assert "entry_type = {" not in output


def test_generate_skips_falsy_fields():
    service = make_service()
    ref = make_reference(
        fields={"author": "", "year": None, "pages": 0, "title": "T"}
    )
    output = service.generate([ref])
    assert "author" not in output
    assert "year" not in output
    assert "pages" not in output
    assert "\ttitle = {T}," in output


@pytest.mark.parametrize("char", ["%", "&", "_", "#"])
def test_generate_escapes_special_characters(char):
    service = make_service()
    ref = make_reference(fields={"title": f"a{char}b"})
    output = service.generate([ref])
    assert f"\ttitle = {{a\\{char}b}}," in output


def test_generate_does_not_escape_url():
    service = make_service()
    ref = make_reference(fields={"url": "https://example.com/a_b?x=1&y=2"})
    output = service.generate([ref])
    assert "\turl = {https://example.com/a_b?x=1&y=2}," in output


def test_generate_emits_int_field_as_text():
    service = make_service()
    ref = make_reference(fields={"year": 2020})
    output = service.generate([ref])
    assert "\tyear = {2020}," in output


def test_generate_multiple_references():
    service = make_service()
    refs = [
        make_reference(key="k1"),
        make_reference(entry_type="book", key="k2", fields={"title": "T"}),
    ]
    output = service.generate(refs)
    assert output.startswith("@article{k1,\n")
    assert "@book{k2,\n" in output
