"""Provides operations for generating the BibTex document."""


class BibTexService:
    def generate(self, references):
        bibtex_code = ""
        for ref in references:
            bibtex_code += f"@{ref.entry_type}{{{ref.key},\n"
            for attribute, value in ref.dict.items():
                if value and attribute not in ("key", "entry_type"):
                    bibtex_code += f"\t{attribute} = {{{self._format(value)}}},\n"
            bibtex_code += "}\n\n"
        return bibtex_code

    def _format(self, value):
        if isinstance(value, int):
            return value

        chars = ("%", "&", "_", "#")
        newi = value
        for c in chars:
            newi = newi.replace(c, "\\" + c)
        return newi


bibtex_service = BibTexService()
