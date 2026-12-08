"""Defines the Flask routes for the application."""

from datetime import datetime

from flask import flash, redirect, render_template, request

from config import app
from services.bibtex_service import bibtex_service
from services.doi_service import doi_service
from services.reference_service import reference_service

keys = [
    "key",
    "entry_type",
    "address",
    "annote",
    "author",
    "booktitle",
    "chapter",
    "crossref",
    "doi",
    "edition",
    "editor",
    "email",
    "eprint",
    "howpublished",
    "institution",
    "isbn",
    "issn",
    "journal",
    "month",
    "note",
    "number",
    "organization",
    "pages",
    "publisher",
    "school",
    "series",
    "title",
    "type",
    "url",
    "volume",
    "year",
    "zblnumber",
]

# Only unconditionally required BibTeX fields are listed here. The app's
# "key" is always required separately; all other keys remain optional.
required_bibtex_fields = {
    "article": ["author", "title", "journal", "year"],
    "book": ["author", "title", "publisher", "year"],
    "booklet": ["title"],
    "conference": ["author", "title", "booktitle", "year"],
    "inbook": ["title", "publisher", "year"],
    "incollection": ["author", "title", "booktitle", "publisher", "year"],
    "inproceedings": ["author", "title", "booktitle", "year"],
    "manual": ["title"],
    "mastersthesis": ["author", "title", "school", "year"],
    "misc": [],
    "phdthesis": ["author", "title", "school", "year"],
    "proceedings": ["title", "year"],
    "techreport": ["author", "title", "institution", "year"],
    "unpublished": ["author", "title", "note"],
}

optional_bibtex_fields = {
    "article": ["volume", "number", "pages", "month", "note"],
    "book": ["volume", "number", "series", "address", "edition", "month", "note"],
    "booklet": ["author", "howpublished", "address", "month", "year", "note"],
    "conference": [
        "editor",
        "volume",
        "number",
        "series",
        "pages",
        "address",
        "month",
        "organization",
        "publisher",
        "note",
    ],
    "inbook": [
        "volume",
        "number",
        "series",
        "type",
        "address",
        "edition",
        "month",
        "note",
    ],
    "incollection": [
        "editor",
        "volume",
        "number",
        "series",
        "type",
        "chapter",
        "pages",
        "address",
        "edition",
        "month",
        "note",
    ],
    "inproceedings": [
        "editor",
        "volume",
        "number",
        "series",
        "pages",
        "address",
        "month",
        "organization",
        "publisher",
        "note",
    ],
    "manual": ["author", "organization", "address", "edition", "month", "year", "note"],
    "mastersthesis": ["type", "address", "month", "note"],
    "misc": ["author", "title", "howpublished", "month", "year", "note"],
    "phdthesis": ["type", "address", "month", "note"],
    "proceedings": [
        "editor",
        "volume",
        "number",
        "series",
        "address",
        "month",
        "organization",
        "publisher",
        "note",
    ],
    "techreport": ["type", "number", "address", "month", "note"],
    "unpublished": ["month", "year"],
}

required_fields = {
    entry_type: (
        required,
        optional_bibtex_fields[entry_type],
        [
            field
            for field in keys
            if field not in ("key", "entry_type")
            and field not in required
            and field not in optional_bibtex_fields[entry_type]
        ],
    )
    for entry_type, required in required_bibtex_fields.items()
}

field_labels = {
    "key": "Citation key",
    "entry_type": "Entry type",
    "address": "Address",
    "annote": "Annotation",
    "author": "Author",
    "booktitle": "Book title",
    "chapter": "Chapter",
    "crossref": "Cross-reference",
    "doi": "DOI",
    "edition": "Edition",
    "editor": "Editor",
    "email": "Email",
    "eprint": "E-print",
    "howpublished": "How published",
    "institution": "Institution",
    "isbn": "ISBN",
    "issn": "ISSN",
    "journal": "Journal",
    "month": "Month",
    "note": "Note",
    "number": "Number",
    "organization": "Organization",
    "pages": "Pages",
    "publisher": "Publisher",
    "school": "School",
    "series": "Series",
    "title": "Title",
    "type": "Type",
    "url": "URL",
    "volume": "Volume",
    "year": "Year",
    "zblnumber": "Zbl number",
}

app.jinja_env.filters["label"] = lambda attribute: field_labels.get(
    attribute, attribute.replace("_", " ").capitalize()
)


@app.route("/")
def index():
    references = reference_service.get_references()
    current_year = datetime.now().year
    return render_template(
        "index.html",
        references=references,
        form_values={},
        required_fields=required_fields,
        fields=keys,
        reference_types=list(required_fields),
        selected_types=list(required_fields),
        filter_values={
            "min_year": 0,
            "max_year": current_year,
            "max_year_limit": current_year,
            "min_year_text": 0,
            "max_year_text": current_year,
            "min_letter": ord("A"),
            "max_letter": ord("Z"),
            "min_letter_text": "A",
            "max_letter_text": "Z",
        },
    )


@app.route("/doi/preview", methods=["POST"])
def preview_doi():
    doi = request.form.get("doi", "").strip()
    result = doi_service.fetch_doi(doi)
    if not result.ok:
        flash(result.error or "Could not fetch DOI metadata")
        current_year = datetime.now().year
        return render_template(
            "index.html",
            references=reference_service.get_references(),
            form_values={},
            required_fields=required_fields,
            fields=keys,
            reference_types=list(required_fields),
            selected_types=list(required_fields),
            filter_values={
                "min_year": 0,
                "max_year": current_year,
                "max_year_limit": current_year,
                "min_year_text": 0,
                "max_year_text": current_year,
                "min_letter": ord("A"),
                "max_letter": ord("Z"),
                "min_letter_text": "A",
                "max_letter_text": "Z",
            },
            doi_value=doi,
        )

    reference_values = doi_service.to_reference_values(result.metadata, doi)
    source_values = {
        key[1:]: value for key, value in reference_values.items() if key.startswith("_")
    }
    reference_values = {
        key: value for key, value in reference_values.items() if not key.startswith("_")
    }
    return render_template(
        "doi_preview.html",
        doi=doi,
        key_value="",
        selected_type="article",
        reference_values=reference_values,
        reference_fields={
            key: value for key, value in reference_values.items()
            if value and key != "entry_type"
        },
        required_fields=required_fields,
        source_values=source_values,
    )


@app.route("/doi/add", methods=["POST"])
def add_doi_reference():
    args = {
        key: (request.form.get(key) or "").strip() or None
        for key in keys
        if key not in ("key", "entry_type")
    }
    args["key"] = request.form.get("key", "").strip()
    selected_type = request.form.get("entry_type", "article").strip()
    if selected_type not in required_fields:
        selected_type = "article"
        error = "Invalid reference type"
    else:
        error = None
    source_values = {
        "container_title": request.form.get("_container_title", "").strip(),
        "event_title": request.form.get("_event_title", "").strip(),
        "institution": request.form.get("_institution", "").strip(),
        "school": request.form.get("_school", "").strip(),
    }
    doi_service.apply_entry_type(args, selected_type, source_values)
    doi = request.form.get("doi", "").strip()

    if not error and not args["key"]:
        error = "key cannot be empty"
    elif not error and reference_service.find_by_key(args["key"]):
        error = "key was already taken"
    elif not error:
        try:
            reference_service.create_reference(args)
        except ValueError as exc:
            error = str(exc)

    if error:
        flash(error)
        return render_template(
            "doi_preview.html",
            doi=doi,
            key_value=args["key"],
            selected_type=selected_type,
            reference_values=args,
            reference_fields={
                key: value for key, value in args.items()
                if value and key not in ("key", "entry_type")
            },
            required_fields=required_fields,
            source_values=source_values,
        )

    return redirect("/")


@app.route("/search", methods=["POST"])
def search_references():
    search_word = request.form.get("search", "").strip()
    current_year = datetime.now().year
    min_year_text = request.form.get("min_year", "0").strip()
    max_year_text = request.form.get("max_year", str(current_year)).strip()
    min_letter_text = request.form.get("min_letter", "A").strip().upper()
    max_letter_text = request.form.get("max_letter", "Z").strip().upper()
    filter_values = {
        "min_year": 0,
        "max_year": current_year,
        "max_year_limit": current_year,
        "min_year_text": min_year_text,
        "max_year_text": max_year_text,
        "min_letter": ord("A"),
        "max_letter": ord("Z"),
        "min_letter_text": min_letter_text,
        "max_letter_text": max_letter_text,
    }
    selected_types = request.form.getlist("types")

    try:
        if not min_year_text or not max_year_text:
            raise ValueError("Both year limits are required")
        reference_service.validate({"year": min_year_text})
        reference_service.validate({"year": max_year_text})
        min_year = int(min_year_text)
        max_year = int(max_year_text)
        if min_year > max_year:
            raise ValueError("Minimum year must not exceed maximum year")
        if len(min_letter_text) != 1 or not "A" <= min_letter_text <= "Z":
            raise ValueError("Minimum title letter must be between A and Z")
        if len(max_letter_text) != 1 or not "A" <= max_letter_text <= "Z":
            raise ValueError("Maximum title letter must be between A and Z")
        if min_letter_text > max_letter_text:
            raise ValueError("Starting title letter must not exceed ending letter")
    except ValueError as error:
        flash(str(error))
        return render_template(
            "index.html",
            references=reference_service.get_references(),
            form_values={},
            required_fields=required_fields,
            fields=keys,
            reference_types=list(required_fields),
            search_word=search_word,
            selected_types=selected_types,
            filter_values=filter_values,
            search_performed=True,
        )

    filter_values.update(
        {
            "min_year": min_year,
            "max_year": max_year,
            "min_letter": ord(min_letter_text),
            "max_letter": ord(max_letter_text),
        }
    )
    references = reference_service.filter(
        {
            "search": search_word,
            "year": (min_year, max_year),
            "letters": (min_letter_text, max_letter_text),
            "types": selected_types,
            "include_undated": (
                min_year == 0 and max_year == filter_values["max_year_limit"]
            ),
        }
    )

    return render_template(
        "index.html",
        references=references,
        form_values={},
        required_fields=required_fields,
        fields=keys,
        reference_types=list(required_fields),
        search_word=search_word,
        selected_types=selected_types,
        filter_values=filter_values,
        search_performed=True,
    )


@app.route("/add_reference", methods=["POST"])
def add_reference():
    args = {}
    for key in keys:
        value = request.form.get(key)
        args[key] = value.strip() if value is not None else None
    if reference_service.find_by_key(args["key"]):
        flash("key was already taken")
        references = reference_service.get_references()
        current_year = datetime.now().year
        return render_template(
            "index.html",
            references=references,
            form_values=args,
            required_fields=required_fields,
            fields=keys,
            reference_types=list(required_fields),
            selected_types=list(required_fields),
            filter_values={
                "min_year": 0,
                "max_year": current_year,
                "max_year_limit": current_year,
                "min_year_text": 0,
                "max_year_text": current_year,
                "min_letter": ord("A"),
                "max_letter": ord("Z"),
                "min_letter_text": "A",
                "max_letter_text": "Z",
            },
        )
    try:
        reference_service.create_reference(args)
    except ValueError as e:
        flash(str(e))
        references = reference_service.get_references()
        current_year = datetime.now().year
        return render_template(
            "index.html",
            references=references,
            form_values=args,
            required_fields=required_fields,
            fields=keys,
            reference_types=list(required_fields),
            selected_types=list(required_fields),
            filter_values={
                "min_year": 0,
                "max_year": current_year,
                "max_year_limit": current_year,
                "min_year_text": 0,
                "max_year_text": current_year,
                "min_letter": ord("A"),
                "max_letter": ord("Z"),
                "min_letter_text": "A",
                "max_letter_text": "Z",
            },
        )

    return redirect("/")


@app.route("/<key>/delete", methods=["POST"])
def remove_reference(key):
    try:
        reference_service.remove_reference(key)
    except KeyError:
        flash(f"No reference with key '{key}'")
    return redirect("/")


@app.route("/<key>/edit", methods=["POST", "GET"])
def edit_reference(key):
    if request.method == "GET":
        reference = reference_service.find_by_key(key)
        return render_template(
            "edit.html",
            reference=reference,
            form_values=reference.dict,
            required_fields=required_fields,
            fields=keys,
        )
    if request.method == "POST":
        args = {}
        for _key in keys:
            value = request.form.get(_key)
            args[_key] = value.strip() if value is not None else None
        if args["key"] != key and reference_service.find_by_key(args["key"]):
            flash("key was already taken")
            reference = reference_service.find_by_key(key)
            return render_template(
                "edit.html",
                reference=reference,
                form_values=args,
                required_fields=required_fields,
                fields=keys,
            )
        try:
            reference_service.validate(args)
            reference_service.remove_reference(key)
            reference_service.create_reference(args)
        except ValueError as e:
            flash(str(e))
            reference = reference_service.find_by_key(key)
            return render_template(
                "edit.html",
                reference=reference,
                form_values=args,
                required_fields=required_fields,
                fields=keys,
            )

    return redirect("/")


@app.route("/generate_bibtex", methods=["POST"])
def generate_bibtex():
    references = [
        reference_service.find_by_key(key)
        for key in request.form.getlist("selected_references")
    ]
    if not references:
        references = reference_service.get_references()
    bibtex_code = bibtex_service.generate(references)
    return render_template("bibtex.html", bibtex_code=bibtex_code)


@app.route("/delete_selected", methods=["POST"])
def delete_selected():
    for key in request.form.getlist("selected_references"):
        reference_service.remove_reference(key)
    return index()


if __name__ == "__main__":
    app.run(port=5001, host="0.0.0.0", debug=True)
