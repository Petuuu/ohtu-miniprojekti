"""Provides operations for generating the BibTeX document."""


class BibTeXService:
    def generate(self, references):
        bibtex_code = ""
        for ref in references:
            bibtex_code += f"@{ref.entry_type}{{{ref.key},\n"
            for attribute, value in ref.dict.items():
                if value and attribute not in ("key", "entry_type"):
                    if attribute == "url":
                        formatted = value
                    else:
                        formatted = self._format(value)

                    bibtex_code += f"\t{attribute} = {{{formatted}}},\n"
            bibtex_code += "}\n\n"
        return bibtex_code

    def _format(self, value):
        if isinstance(value, int):
            return value

        chars = ("%", "&", "_", "#")
        for c in chars:
            value = value.replace(c, "\\" + c)
        return value


bibtex_service = BibTeXService()
