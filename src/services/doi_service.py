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

    @staticmethod
    def _text(value):
        if isinstance(value, list):
            return "; ".join(str(item) for item in value if isinstance(item, (str, int, float)))
        return value if isinstance(value, str) else ""

    @classmethod
    def _names(cls, metadata, role):
        names = metadata.get(role, [])
        if not isinstance(names, list):
            return ""
        people = []
        for name in names:
            if isinstance(name, dict):
                person = cls._text(name.get("literal")) or ", ".join(
                    part
                    for part in (
                        cls._text(name.get("family")),
                        cls._text(name.get("given")),
                    )
                    if part
                )
                if person:
                    people.append(person)
        return " and ".join(people)

    @staticmethod
    def _date(metadata):
        for key in ("issued", "published-print", "published-online", "created"):
            date = metadata.get(key)
            parts = date.get("date-parts", []) if isinstance(date, dict) else []
            if isinstance(parts, list) and parts and isinstance(parts[0], list) and parts[0]:
                return str(parts[0][0]), str(parts[0][1]) if len(parts[0]) > 1 else ""
        return "", ""

    @classmethod
    def to_reference_values(cls, metadata, doi):
        fields = {
            "chapter": "chapter-number", "edition": "edition", "howpublished": "medium",
            "institution": "institution", "isbn": "ISBN", "issn": "ISSN",
            "organization": "organization", "pages": "page", "publisher": "publisher",
            "school": "school", "series": "collection-title", "title": "title",
            "type": "genre", "volume": "volume",
        }
        year, month = cls._date(metadata)
        container = cls._text(metadata.get("container-title"))
        values = {field: cls._text(metadata.get(source)) for field, source in fields.items()}
        values.update({
            "entry_type": "article",
            "address": cls._text(metadata.get("publisher-place"))
            or cls._text(metadata.get("event-place")),
            "author": cls._names(metadata, "author"),
            "doi": cls._text(metadata.get("DOI")) or doi,
            "editor": cls._names(metadata, "editor"),
            "journal": container,
            "month": month,
            "number": cls._text(metadata.get("issue")) or cls._text(metadata.get("number")),
            "url": cls._text(metadata.get("URL")) or f"https://doi.org/{doi}",
            "year": year,
            "_container_title": container,
            "_event_title": cls._text(metadata.get("event-title")),
        })
        return values

    @classmethod
    def apply_entry_type(cls, args, entry_type, source_values):
        args.update(entry_type=entry_type, journal=None, booktitle=None)
        container = cls._text(source_values.get("container_title"))
        event = cls._text(source_values.get("event_title"))
        if entry_type == "article":
            args["journal"] = container or None
        elif entry_type in ("conference", "inbook", "incollection", "inproceedings"):
            args["booktitle"] = container or event or None
        elif entry_type in ("techreport", "phdthesis", "mastersthesis"):
            field = "institution" if entry_type == "techreport" else "school"
            args[field] = args.get(field) or args.get("publisher")
            args["howpublished"] = args.get("howpublished") or container or None
        elif entry_type in ("book", "proceedings"):
            args["series"] = args.get("series") or container or None
        else:
            args["howpublished"] = args.get("howpublished") or container or None


doi_service = DOIService()
