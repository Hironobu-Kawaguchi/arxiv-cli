from __future__ import annotations

from typing import Iterable, List, Dict, Any
from shutil import get_terminal_size

from rich.console import Console
from rich.table import Table
from rich.panel import Panel

from ...domain.models.paper import Paper
from ...domain.models.bookmark import Bookmark
from ...infrastructure.storage.download_history import DownloadRecord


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


def paper_to_dict(p: Paper) -> Dict[str, Any]:
    return {
        "id": p.id,
        "title": p.title,
        "authors": [a.name for a in p.authors],
        "summary": p.summary,
        "published_date": p.published_date.isoformat(),
        "updated_date": p.updated_date.isoformat(),
        "categories": p.categories,
        "pdf_url": p.pdf_url,
        "abs_url": p.abs_url,
    }


def bookmark_to_dict(b: Bookmark) -> Dict[str, Any]:
    return {
        "paper_id": b.paper_id,
        "tags": sorted(list(b.tags)),
        "status": b.read_status,
        "saved_date": b.saved_date.isoformat(),
        "rating": b.rating,
    }


def print_paper_details(p: Paper, *, plain: bool = False, no_truncate: bool = False) -> None:
    summary = p.summary if no_truncate else truncate(p.summary, 200)
    if plain:
        print(f"ID: {p.id}")
        print(f"Title: {p.title}")
        print(f"Authors: {p.get_authors_string()}")
        print(f"Date: {p.get_formatted_date()}")
        print(f"Categories: {', '.join(p.categories)}")
        print(f"Summary: {summary}")
        print(f"ABS: {p.abs_url}")
        print(f"PDF: {p.pdf_url}")
        print("")
        return
    body = (
        f"[bold]ID[/]: {p.id}\n[bold]Title[/]: {p.title}\n[bold]Authors[/]: {p.get_authors_string()}\n"
        f"[bold]Date[/]: {p.get_formatted_date()}\n[bold]Categories[/]: {', '.join(p.categories)}\n"
        f"[bold]Summary[/]: {summary}\n[bold]ABS[/]: {p.abs_url}\n[bold]PDF[/]: {p.pdf_url}"
    )
    _console(plain).print(Panel(body, title="Paper Details", expand=False))


def record_to_dict(r: DownloadRecord) -> Dict[str, Any]:
    return {"timestamp": r.timestamp, "arxiv_id": r.arxiv_id, "format": r.format, "path": r.path}


def print_history(
    records: Iterable[DownloadRecord],
    *,
    columns: List[str] | None = None,
    plain: bool = False,
) -> None:
    cols = columns or ["timestamp", "id", "format", "path"]
    if plain:
        for r in records:
            row = []
            if "timestamp" in cols:
                row.append(r.timestamp)
            if "id" in cols:
                row.append(r.arxiv_id)
            if "format" in cols:
                row.append(r.format)
            if "path" in cols:
                row.append(r.path)
            print(" | ".join(row))
        return
    table = Table(show_header=True, header_style="bold")
    for c in cols:
        table.add_column(c.upper())
    for r in records:
        values = []
        for c in cols:
            if c == "timestamp":
                values.append(r.timestamp)
            elif c == "id":
                values.append(f"[bold]{r.arxiv_id}[/bold]")
            elif c == "format":
                values.append(r.format)
            elif c == "path":
                values.append(r.path)
            else:
                values.append("")
        table.add_row(*values)
    _console(plain).print(table)


def print_download_results(results: Dict[str, Any], *, plain: bool = False) -> None:
    if plain:
        for k, v in results.items():
            print(f"{k}: {v}")
        return
    table = Table(show_header=True, header_style="bold")
    table.add_column("FORMAT")
    table.add_column("PATH")
    for k, v in results.items():
        table.add_row(k, str(v))
    _console(plain).print(table)
