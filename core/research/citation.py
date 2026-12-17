#!/usr/bin/env python3
"""citation.py — Format citations in APA, IEEE, or BibTeX."""


def format_citation(author: str, year: int, title: str, venue: str = "Preprint", style: str = "apa") -> str:
    s = style.lower()
    if s == "bibtex":
        key = f"{author.split()[-1].lower()}{year}"
        return f"@article{{{key}, author={{ {author} }}, title={{ {title} }}, year={{ {year} }}, journal={{ {venue} }}}}"
    if s == "ieee":
        return f'{author}, "{title}," {venue}, {year}.'
    return f"{author} ({year}). {title}. {venue}."
