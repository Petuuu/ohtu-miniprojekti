"""Tests for ReferenceService."""

from datetime import datetime
from unittest.mock import Mock

import pytest

from models.reference import Reference
from repositories.reference_repository import ReferenceRepository
from services.reference_service import ReferenceService


def make_service(repo=None):
    repo = repo or Mock(spec=ReferenceRepository)
    return ReferenceService(repo), repo


def test_create_reference_calls_repository_with_reference():
    service, repo = make_service()
    args = {"key": "k1", "author": "Some Author", "title": "Some title", "year": "2020"}

    service.validate = Mock(return_value=None)

    service.create_reference(args)

    service.validate.assert_called_once_with(args)
    repo.create_reference.assert_called_once()
    created = repo.create_reference.call_args[0][0]
    assert isinstance(created, Reference)
    assert created.key == "k1"
    assert created.author == "Some Author"
    assert created.title == "Some title"
    assert created.year == "2020"


def test_get_search_remove_find_delegate_to_repository():
    service, repo = make_service()
    repo.get_references.return_value = ["r1"]
    repo.search_references.return_value = ["r2"]
    repo.find_by_key.return_value = "r3"

    assert service.get_references() == ["r1"]
    repo.get_references.assert_called_once()

    assert service.search_references("term") == ["r2"]
    repo.search_references.assert_called_once_with("term")

    service.remove_reference("k")
    repo.remove_reference.assert_called_once_with("k")

    assert service.find_by_key("k") == "r3"
    repo.find_by_key.assert_called_once_with("k")


def test_filter_default_letter_range_includes_nonletter_and_missing_titles():
    service, repo = make_service()
    references = [
        Reference(key="digit", entry_type="article", title="2", year=3),
        Reference(key="letter", entry_type="article", title="peli", year=205),
        Reference(key="empty", entry_type="article", title="", year=1500),
    ]
    repo.search_references.return_value = references
    repo.get_references.return_value = references

    results = service.filter(
        {
            "search": "",
            "year": (0, datetime.now().year),
            "letters": ("A", "Z"),
            "types": ["article"],
            "include_undated": True,
        }
    )

    assert [reference.key for reference in results] == [
        "digit",
        "letter",
        "empty",
    ]


def test_validate_accepts_valid_args():
    service, _ = make_service()
    args = {"title": "T", "year": str(datetime.now().year), "abstract": "ok"}
    service.validate(args)


def test_validate_non_integer_year_raises():
    service, _ = make_service()
    with pytest.raises(ValueError) as e:
        service.validate({"year": "not-an-int"})
    assert "year must be integer" in str(e.value)


def test_validate_future_year_raises():
    service, _ = make_service()
    future = datetime.now().year + 1
    with pytest.raises(ValueError) as e:
        service.validate({"year": str(future)})
    assert "year must not be negative or in the future" in str(e.value)


def test_validate_negative_year_raises():
    service, _ = make_service()
    with pytest.raises(ValueError) as e:
        service.validate({"year": "-1"})
    assert "year must not be negative or in the future" in str(e.value)


def test_validate_too_long_field_raises():
    service, _ = make_service()
    long_text = "a" * 1001
    with pytest.raises(ValueError) as e:
        service.validate({"abstract": long_text})
    assert "abstract is too long (max 1000)" in str(e.value)


def test_validate_ignores_falsy_values():
    service, _ = make_service()
    service.validate({"title": "", "year": None, "pages": 0})


def test_validate_year_zero_string_allowed():
    service, _ = make_service()
    service.validate({"year": "0"})


def test_validate_integer_key_raises():
    service, _ = make_service()
    with pytest.raises(ValueError) as e:
        service.validate({"key": "123"})
    assert "key must not be an integer" in str(e.value)


def test_validate_key_with_hash_raises():
    service, _ = make_service()
    with pytest.raises(ValueError) as e:
        service.validate({"key": "a#b"})
    assert "key must not include character '#'" in str(e.value)


def test_validate_key_with_text_and_integer_passes():
    service, _ = make_service()
    service.validate({"key": "stanford2020"})


def test_create_reference_calls_validate_and_prevents_repository_on_validate_error():
    service, repo = make_service()
    args = {"key": "k1"}
    service.validate = Mock(side_effect=ValueError("invalid"))

    with pytest.raises(ValueError):
        service.create_reference(args)

    service.validate.assert_called_once_with(args)
    repo.create_reference.assert_not_called()
