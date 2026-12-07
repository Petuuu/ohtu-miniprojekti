"""Provides operations for fetching DOI metadata."""

import json
from dataclasses import dataclass
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen


@dataclass(frozen=True)
class DOIResult:
    """Metadata preview or a frontend-safe fetch error."""

    metadata: dict[str, object] | None = None
    error_code: str | None = None
    error: str | None = None

    @property
    def ok(self) -> bool:
        return self.metadata is not None


class DOIService:
    def fetch_doi(self, doi: str) -> DOIResult:
        if not isinstance(doi, str) or not doi.strip():
            return DOIResult(error_code="invalid_doi", error="DOI cannot be empty")

        request = Request(
            f"https://doi.org/{quote(doi.strip(), safe='/')}",
            headers={"Accept": "application/vnd.citationstyles.csl+json"},
        )

        try:
            with urlopen(request, timeout=15) as response:
                data = json.load(response)
        except HTTPError as exc:
            return DOIResult(
                error_code="resolver_http_error",
                error=f"DOI resolver returned HTTP {exc.code}",
            )
        except (URLError, TimeoutError, OSError):
            return DOIResult(
                error_code="resolver_unavailable",
                error="Could not reach DOI resolver",
            )
        except (json.JSONDecodeError, UnicodeDecodeError):
            return DOIResult(
                error_code="invalid_response",
                error="DOI resolver returned invalid JSON",
            )

        if not isinstance(data, dict):
            return DOIResult(
                error_code="invalid_response",
                error="DOI resolver returned unexpected data",
            )

        return DOIResult(metadata=data)


doi_service = DOIService()
