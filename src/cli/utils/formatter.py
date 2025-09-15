from __future__ import annotations

from shutil import get_terminal_size
from textwrap import fill, wrap
from typing import Any, Dict, Iterable, List, Tuple

from rich import box
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from ...domain.models.paper import Paper
from ...domain.models.bookmark import Bookmark
from ...infrastructure.storage.download_history import DownloadRecord

DEFAULT_TERMINAL_WIDTH = 100

_PAPER_LAYOUT: Dict[str, Dict[str, float]] = {
    "id": {"ratio": 0.15, "min": 12},
    "title": {"ratio": 0.35, "min": 28},
    "authors": {"ratio": 0.2, "min": 20},
    "date": {"ratio": 0.1, "min": 12},
    "cats": {"ratio": 0.2, "min": 18},
}

_BOOKMARK_LAYOUT: Dict[str, Dict[str, float]] = {
    "id": {"ratio": 0.3, "min": 20},
    "tags": {"ratio": 0.3, "min": 18},
    "status": {"ratio": 0.15, "min": 12},
    "rating": {"ratio": 0.1, "min": 8},
    "notes": {"ratio": 0.4, "min": 24},
    "formats": {"ratio": 0.15, "min": 12},
}

_HISTORY_LAYOUT: Dict[str, Dict[str, float]] = {
    "timestamp": {"ratio": 0.2, "min": 20},
    "id": {"ratio": 0.2, "min": 16},
    "format": {"ratio": 0.1, "min": 10},
    "path": {"ratio": 0.5, "min": 24},
}

_STATUS_STYLES: Dict[str, Tuple[str, str]] = {
    "ok": ("SUCCESS", "green"),
    "success": ("SUCCESS", "green"),
    "skipped": ("SKIPPED", "yellow"),
    "warning": ("SKIPPED", "yellow"),
    "error": ("FAILED", "red"),
    "fail": ("FAILED", "red"),
    "failed": ("FAILED", "red"),
}

_STATUS_MARKERS: Dict[str, str] = {
    "ok": "[OK]",
    "success": "[OK]",
    "skipped": "[--]",
    "warning": "[--]",
    "error": "[X]",
    "fail": "[X]",
    "failed": "[X]",
}


def _terminal_width() -> int:
    try:
        return get_terminal_size().columns
    except OSError:
        return DEFAULT_TERMINAL_WIDTH


def _console(plain: bool) -> Console:
    return Console(force_terminal=not plain, no_color=plain, width=_terminal_width())


def truncate(text: str, limit: int = 60) -> str:
    return text if len(text) <= limit else text[: limit - 1] + "…"


def _compute_column_widths(
    columns: List[str],
    layout: Dict[str, Dict[str, float]],
    *,
    width: int | None = None,
) -> Dict[str, int]:
    total_width = width or _terminal_width()
    ratios = [layout.get(col, {}).get("ratio", 1.0) for col in columns]
    total_ratio = sum(ratios) or 1.0
    min_sum = sum(int(layout.get(col, {}).get("min", 8)) for col in columns)
    available = max(total_width - 6, min_sum)

    widths: Dict[str, int] = {}
    for col, ratio in zip(columns, ratios):
        conf = layout.get(col, {})
        min_width = int(conf.get("min", 8))
        computed = int(available * (ratio / total_ratio))
        widths[col] = max(min_width, computed)

    excess = sum(widths.values()) - available
    if excess > 0:
        adjustable = sorted(
            columns,
            key=lambda c: widths[c] - int(layout.get(c, {}).get("min", 8)),
            reverse=True,
        )
        for col in adjustable:
            min_width = int(layout.get(col, {}).get("min", 8))
            headroom = widths[col] - min_width
            if headroom <= 0:
                continue
            reduce_by = min(excess, headroom)
            widths[col] -= reduce_by
            excess -= reduce_by
            if excess <= 0:
                break
    return widths


def _format_plain_row(
    data: List[Tuple[str, str]],
    widths: Dict[str, int],
    *,
    wrap_long: bool,
) -> str:
    if not data:
        return ""

    if not wrap_long:
        parts = []
        for key, value in data:
            limit = max(8, widths.get(key, 16))
            parts.append(truncate(value, limit))
        return " | ".join(parts)

    wrapped_columns: List[Tuple[str, List[str]]] = []
    for key, value in data:
        col_width = max(8, widths.get(key, 16))
        segments = wrap(value, width=col_width) or [""]
        wrapped_columns.append((key, segments))

    max_lines = max(len(segments) for _, segments in wrapped_columns)
    lines: List[str] = []
    for idx in range(max_lines):
        pieces = []
        for key, segments in wrapped_columns:
            col_width = max(8, widths.get(key, 16))
            segment = segments[idx] if idx < len(segments) else ""
            pieces.append(segment.ljust(col_width))
        lines.append(" | ".join(piece.rstrip() for piece in pieces).rstrip())
    return "\n".join(lines)


def _paper_values(p: Paper, columns: List[str], *, no_truncate: bool) -> List[Tuple[str, str]]:
    values: List[Tuple[str, str]] = []
    for col in columns:
        if col == "id":
            values.append((col, p.id))
        elif col == "title":
            values.append((col, p.title))
        elif col == "authors":
            max_authors = 5 if no_truncate else 3
            values.append((col, p.get_authors_string(max_authors=max_authors)))
        elif col == "date":
            values.append((col, p.get_formatted_date()))
        elif col == "cats":
            cats = p.categories if no_truncate else p.categories[:3]
            cats_text = ", ".join(cats)
            if not no_truncate and len(p.categories) > 3:
                cats_text += "…"
            values.append((col, cats_text))
        else:
            values.append((col, ""))
    return values


def _bookmark_values(b: Bookmark, columns: List[str], *, no_truncate: bool) -> List[Tuple[str, str]]:
    values: List[Tuple[str, str]] = []
    for col in columns:
        if col == "id":
            values.append((col, b.paper_id))
        elif col == "tags":
            tag_text = ", ".join(sorted(b.tags)) or "-"
            values.append((col, tag_text))
        elif col == "status":
            values.append((col, b.read_status))
        elif col == "rating":
            values.append((col, str(b.rating) if b.rating is not None else "-"))
        elif col == "notes":
            values.append((col, b.notes))
        elif col == "formats":
            values.append((col, ", ".join(sorted(b.download_formats)) or "-"))
        elif col == "downloaded":
            values.append((col, "yes" if b.is_downloaded else "no"))
        elif col == "saved":
            values.append((col, b.saved_date.isoformat(timespec="seconds")))
        elif col == "accessed":
            values.append(
                (col, b.last_accessed.isoformat(timespec="seconds") if b.last_accessed else "-")
            )
        else:
            values.append((col, ""))
    return values


def print_papers(
    papers: Iterable[Paper],
    *,
    columns: List[str] | None = None,
    plain: bool = False,
    no_truncate: bool = False,
) -> None:
    cols = columns or ["id", "title", "authors", "date", "cats"]
    widths = _compute_column_widths(cols, _PAPER_LAYOUT)

    if plain:
        for p in papers:
            values = _paper_values(p, cols, no_truncate=no_truncate)
            text = _format_plain_row(values, widths, wrap_long=no_truncate)
            if text:
                print(text)
        return

    console = _console(plain)
    table = Table(
        show_header=True,
        header_style="bold cyan",
        box=box.SIMPLE_HEAD,
        expand=True,
        pad_edge=False,
    )
    for col in cols:
        max_width = widths.get(col, 16)
        if col in {"id", "date"}:
            table.add_column(col.upper(), max_width=max_width, overflow="ellipsis", no_wrap=True)
        else:
            overflow = "fold" if no_truncate else "ellipsis"
            table.add_column(col.upper(), max_width=max_width, overflow=overflow, no_wrap=not no_truncate)

    for p in papers:
        values = _paper_values(p, cols, no_truncate=no_truncate)
        row: List[str] = []
        for key, value in values:
            if key == "id":
                row.append(f"[bold]{value}[/bold]")
            else:
                row.append(value)
        table.add_row(*row)
    console.print(table)


def print_bookmarks(
    bookmarks: Iterable[Bookmark],
    *,
    columns: List[str] | None = None,
    plain: bool = False,
    no_truncate: bool = False,
) -> None:
    cols = columns or ["id", "tags", "status"]
    widths = _compute_column_widths(cols, _BOOKMARK_LAYOUT)

    if plain:
        for b in bookmarks:
            values = _bookmark_values(b, cols, no_truncate=no_truncate)
            text = _format_plain_row(values, widths, wrap_long=no_truncate)
            if text:
                print(text)
        return

    console = _console(plain)
    table = Table(
        show_header=True,
        header_style="bold cyan",
        box=box.SIMPLE_HEAD,
        expand=True,
        pad_edge=False,
    )
    for col in cols:
        max_width = widths.get(col, 16)
        overflow = "fold" if (no_truncate and col not in {"id", "status", "rating"}) else "ellipsis"
        no_wrap = not (no_truncate and col not in {"id", "status", "rating"})
        table.add_column(col.upper(), max_width=max_width, overflow=overflow, no_wrap=no_wrap)

    for b in bookmarks:
        values = _bookmark_values(b, cols, no_truncate=no_truncate)
        row = [value for _, value in values]
        if "id" in cols:
            idx = cols.index("id")
            row[idx] = f"[bold]{row[idx]}[/bold]"
        table.add_row(*row)
    console.print(table)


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
    summary_text = p.summary if no_truncate else truncate(p.summary, 400)
    if plain:
        width = max(40, _terminal_width() - 12)
        fields = [
            ("ID", p.id),
            ("Title", p.title),
            ("Authors", p.get_authors_string(max_authors=8)),
            ("Date", p.get_formatted_date()),
            ("Categories", ", ".join(p.categories)),
        ]
        for label, value in fields:
            print(f"{label}: {value}")
        wrapped_summary = fill(
            summary_text,
            width=width,
            subsequent_indent=" " * (len("Summary") + 2),
        )
        print(f"Summary: {wrapped_summary}")
        print(f"ABS: {p.abs_url}")
        print(f"PDF: {p.pdf_url}")
        print("")
        return

    console = _console(plain)
    grid = Table.grid(padding=(0, 1))
    grid.add_column(style="bold cyan", justify="right", no_wrap=True)
    grid.add_column(ratio=1, overflow="fold")
    grid.add_row("ID", Text(p.id, style="bold"))
    grid.add_row("Title", Text(p.title, overflow="fold"))
    grid.add_row("Authors", Text(p.get_authors_string(max_authors=8), overflow="fold"))
    grid.add_row("Date", Text(p.get_formatted_date()))
    grid.add_row("Categories", Text(", ".join(p.categories), overflow="fold"))
    grid.add_row("Summary", Text(summary_text, overflow="fold"))
    grid.add_row("ABS", Text(p.abs_url, style="cyan", overflow="fold"))
    grid.add_row("PDF", Text(p.pdf_url, style="cyan", overflow="fold"))
    panel = Panel(
        grid,
        title="Paper Details",
        title_align="left",
        border_style="cyan",
        padding=(1, 2),
        box=box.ROUNDED,
    )
    console.print(panel)


def record_to_dict(r: DownloadRecord) -> Dict[str, Any]:
    return {"timestamp": r.timestamp, "arxiv_id": r.arxiv_id, "format": r.format, "path": r.path}


def print_history(
    records: Iterable[DownloadRecord],
    *,
    columns: List[str] | None = None,
    plain: bool = False,
) -> None:
    cols = columns or ["timestamp", "id", "format", "path"]
    widths = _compute_column_widths(cols, _HISTORY_LAYOUT)

    if plain:
        for r in records:
            values: List[Tuple[str, str]] = []
            for col in cols:
                if col == "timestamp":
                    values.append((col, r.timestamp))
                elif col == "id":
                    values.append((col, r.arxiv_id))
                elif col == "format":
                    values.append((col, r.format))
                elif col == "path":
                    values.append((col, r.path))
                else:
                    values.append((col, ""))
            text = _format_plain_row(values, widths, wrap_long=True)
            if text:
                print(text)
        return

    console = _console(plain)
    table = Table(
        show_header=True,
        header_style="bold cyan",
        box=box.SIMPLE_HEAD,
        expand=True,
        pad_edge=False,
    )
    for col in cols:
        max_width = widths.get(col, 16)
        overflow = "fold" if col == "path" else "ellipsis"
        no_wrap = col != "path"
        table.add_column(col.upper(), max_width=max_width, overflow=overflow, no_wrap=no_wrap)

    for r in records:
        row: List[str] = []
        for col in cols:
            if col == "timestamp":
                row.append(r.timestamp)
            elif col == "id":
                row.append(f"[bold]{r.arxiv_id}[/bold]")
            elif col == "format":
                row.append(r.format)
            elif col == "path":
                row.append(r.path)
            else:
                row.append("")
        table.add_row(*row)
    console.print(table)


def _parse_download_result(value: Any) -> Tuple[str, str, str | None]:
    if isinstance(value, dict):
        status = str(value.get("status", "ok")).lower()
        location = value.get("path") or value.get("location") or ""
        message = value.get("message") or value.get("detail") or None
        return status, str(location), str(message) if message is not None else None
    return "ok", str(value), None


def print_download_results(results: Dict[str, Any], *, plain: bool = False) -> None:
    if plain:
        for fmt, raw in results.items():
            status, location, message = _parse_download_result(raw)
            marker = _STATUS_MARKERS.get(status, "[??]")
            detail = location
            if message and message not in (location, ""):
                detail = f"{detail} ({message})" if detail else message
            detail = detail or "-"
            print(f"{marker} {fmt}: {detail}")
        return

    console = _console(plain)
    table = Table(
        show_header=True,
        header_style="bold cyan",
        box=box.SIMPLE_HEAD,
        expand=True,
        pad_edge=False,
    )
    table.add_column("FORMAT", style="bold")
    table.add_column("STATUS", justify="center")
    table.add_column("LOCATION", overflow="fold")

    for fmt, raw in results.items():
        status, location, message = _parse_download_result(raw)
        label, color = _STATUS_STYLES.get(status, (status.upper(), "magenta"))
        status_text = Text(label, style=f"bold {color}")
        location_text = location or "-"
        if message and message not in (location, ""):
            location_text = f"{location_text}\n{message}" if location_text != "-" else message
        table.add_row(fmt.upper(), status_text, Text(location_text, overflow="fold"))

    console.print(table)
