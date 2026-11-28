"""Write the People section of README.md and README.es.md from docs/src/data/people.json.

The same file feeds the People page of the docs (docs/src/components/People.astro), so the list of
people who help Pyzed lives in one place. To thank someone, add them to the JSON and run:

    python scripts/people.py           # rewrites the block between the people markers in both READMEs
    python scripts/people.py --check   # fails if a README is out of date (tests/test_people.py)
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# Each README with its words: the maintainer, the contributors and the line that links the docs page.
READMES = {
    "README.md": (
        "Maintainer",
        "Contributors",
        "thanks to everyone who reports bugs, proposes features and sends code.",
        "See [People](https://albakore.github.io/pyzed/contributing/people/) for what each person did.",
    ),
    "README.es.md": (
        "Mantenedor",
        "Colaboradores",
        "gracias a todas las personas que reportan errores, proponen funciones y envían código.",
        "En [Personas](https://albakore.github.io/pyzed/es/contributing/people/) está lo que aportó cada una.",
    ),
}
PEOPLE = ROOT / "docs" / "src" / "data" / "people.json"
START, END = "<!-- people:start -->", "<!-- people:end -->"


def _cell(person: dict) -> str:
    login = person["login"]
    return (
        f'<td align="center"><a href="https://github.com/{login}">'
        f'<img src="https://github.com/{login}.png?size=128" width="64" height="64" alt="{login}"><br>'
        f"<sub><b>{person.get('name', login)}</b></sub></a></td>"
    )


def _table(people: list[dict]) -> str:
    return "<table><tr>" + "".join(_cell(p) for p in people) + "</tr></table>"


def block(data: dict, words: tuple[str, str, str, str]) -> str:
    maintainer, contributors_title, thanks, see = words
    lines = [START, "", f"**{maintainer}**", "", _table(data["maintainers"]), ""]
    contributors = data.get("contributors", [])
    if contributors:
        lines += [f"**{contributors_title}**: {thanks}", "", _table(contributors), ""]
    lines += [see, END]
    return "\n".join(lines)


def render(readme: str, data: dict, words: tuple[str, str, str, str]) -> str:
    head, _, rest = readme.partition(START)
    _, _, tail = rest.partition(END)
    if not rest:
        raise SystemExit(f"a README has no {START} marker")
    return head + block(data, words) + tail


def main(argv: list[str]) -> int:
    data = json.loads(PEOPLE.read_text(encoding="utf-8"))
    stale = []
    for name, words in READMES.items():
        path = ROOT / name
        current = path.read_text(encoding="utf-8")
        new = render(current, data, words)
        if new == current:
            continue
        if "--check" in argv:
            stale.append(name)
        else:
            path.write_text(new, encoding="utf-8")
    if stale:
        print(f"{', '.join(stale)} out of date: run python scripts/people.py")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
