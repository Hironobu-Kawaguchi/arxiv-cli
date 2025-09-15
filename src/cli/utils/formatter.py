from __future__ import annotations

from typing import Iterable

from ...domain.models.paper import Paper
from ...domain.models.bookmark import Bookmark


def print_papers(papers: Iterable[Paper]) -> None:
    for p in papers:
        authors = p.get_authors_string()
        print(f"- {p.title} | {authors} | {p.id}")


def print_bookmarks(bookmarks: Iterable[Bookmark]) -> None:
    for b in bookmarks:
        tag = f" [tags: {', '.join(sorted(b.tags))}]" if b.tags else ""
        print(f"- {b.paper_id}{tag} ({b.read_status})")


def print_info(message: str) -> None:
    print(message)
