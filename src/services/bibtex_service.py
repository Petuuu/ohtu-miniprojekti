"""Provides operations for generating the BibTex document."""


class BibTexService:
    def generate(self, references):
        bibtex_code = ""
        for ref in references:
            bibtex_code += f"@{ref.entry_type}{"{"}{ref.key},\n"
            for attribute, value in ref._dict.items():
                if value and attribute not in ("key", "entry_type"):
                    bibtex_code += f"\t{attribute}: {"{"}{value}{"}"},\n"
            bibtex_code += "}\n\n"
        return bibtex_code


bibtex_service = BibTexService()
