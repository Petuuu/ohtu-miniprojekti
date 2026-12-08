"""Tests for DOIService."""

from io import BytesIO
from unittest.mock import patch
from urllib.error import HTTPError, URLError

import pytest

from services.doi_service import DOIService


def test_fetch_doi_returns_csl_metadata():
    response = BytesIO(b'{"title": "A paper", "DOI": "10.1234/example"}')

    with patch("services.doi_service.urlopen", return_value=response) as urlopen:
        result = DOIService().fetch_doi(" 10.1234/example ")

    assert result.ok
    assert result.metadata == {"title": "A paper", "DOI": "10.1234/example"}
    urlopen.assert_called_once()
    assert urlopen.call_args.kwargs["timeout"] == 15


def test_fetch_doi_rejects_empty_doi_without_network_call():
    with patch("services.doi_service.urlopen") as urlopen:
        result = DOIService().fetch_doi("  ")

    assert not result.ok
    assert result.error_code == "Invalid DOI"
    urlopen.assert_not_called()


@pytest.mark.parametrize(
    ("failure", "error_code"),
    [
        (
            HTTPError("https://doi.org/10.1234/missing", 404, "Not Found", None, None),
            "DOI lookup failed",
        ),
        (URLError("connection failed"), "Connection issue"),
        (TimeoutError(), "Connection issue"),
    ],
)
def test_fetch_doi_returns_resolver_errors(failure, error_code):
    with patch("services.doi_service.urlopen", side_effect=failure):
        result = DOIService().fetch_doi("10.1234/example")

    assert not result.ok
    assert result.error_code == error_code
    assert result.error
    if isinstance(failure, HTTPError):
        assert result.error == "Could not retrieve DOI metadata"


@pytest.mark.parametrize("body", [b"not json", b"[]"])
def test_fetch_doi_returns_invalid_response_error(body):
    with patch("services.doi_service.urlopen", return_value=BytesIO(body)):
        result = DOIService().fetch_doi("10.1234/example")

    assert not result.ok
    assert result.error_code == "Invalid DOI response"
