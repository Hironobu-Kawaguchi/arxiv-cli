from __future__ import annotations

from typing import Iterable, List
from shutil import get_terminal_size

from rich.console import Console
from rich.table import Table

from ...domain.models.paper import Paper
from ...domain.models.bookmark import Bookmark


def _console(plain: bool) -> Console:
    return Console(force_terminal=not plain, no_color=plain, width=get_terminal_size().columns)


def truncate(text: str, limit: int = 60) -> str:
    return text if len(text) <= limit else text[: limit - 1] + "…"


def print_papers(
    papers: Iterable[Paper],
    *,
    columns: List[str] | None = None,
    plain: bool = False,
    no_truncate: bool = False,
) -> None:
    cols = columns or ["id", "title", "authors", "date", "cats"]
    if plain:
        for p in papers:
            row = []
            if "id" in cols:
                row.append(p.id)
            if "title" in cols:
                t = p.title if no_truncate else truncate(p.title)
                row.append(t)
            if "authors" in cols:
                a = p.get_authors_string()
                row.append(a if no_truncate else truncate(a))
            if "date" in cols:
                row.append(p.get_formatted_date())
            if "cats" in cols:
                row.append(", ".join(p.categories[:3]) + ("…" if len(p.categories) > 3 else ""))
            print(" | ".join(row))
        return

    table = Table(show_header=True, header_style="bold")
    for c in cols:
        table.add_column(c.upper())
    for p in papers:
        values = []
        for c in cols:
            if c == "id":
                values.append(f"[bold]{p.id}[/bold]")
            elif c == "title":
                t = p.title if no_truncate else truncate(p.title)
                values.append(t)
            elif c == "authors":
                a = p.get_authors_string()
                values.append(a if no_truncate else truncate(a))
            elif c == "date":
                values.append(p.get_formatted_date())
            elif c == "cats":
                cats = ", ".join(p.categories[:3]) + ("…" if len(p.categories) > 3 else "")
                values.append(cats)
            else:
                values.append("")
        table.add_row(*values)
    _console(plain).print(table)


def print_bookmarks(
    bookmarks: Iterable[Bookmark],
    *,
    columns: List[str] | None = None,
    plain: bool = False,
    no_truncate: bool = False,
) -> None:
    cols = columns or ["id", "tags", "status"]
    if plain:
        for b in bookmarks:
            row = []
            if "id" in cols:
                row.append(b.paper_id)
            if "tags" in cols:
                row.append(", ".join(sorted(b.tags)))
            if "status" in cols:
                row.append(b.read_status)
            print(" | ".join(row))
        return

    table = Table(show_header=True, header_style="bold")
    for c in cols:
        table.add_column(c.upper())
    for b in bookmarks:
        values = []
        for c in cols:
            if c == "id":
                values.append(f"[bold]{b.paper_id}[/bold]")
            elif c == "tags":
                values.append(", ".join(sorted(b.tags)))
            elif c == "status":
                values.append(b.read_status)
            else:
                values.append("")
        table.add_row(*values)
    _console(plain).print(table)


def print_info(message: str) -> None:
    print(message)
