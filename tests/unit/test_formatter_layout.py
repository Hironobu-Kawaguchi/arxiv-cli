from __future__ import annotations

import io
from datetime import datetime

from rich.console import Console

from src.cli.utils import formatter
from src.domain.models.author import Author
from src.domain.models.paper import Paper


def _sample_paper(summary: str = "summary") -> Paper:
    return Paper(
        id="2301.12345",
        title="Deep Learning Advances in ArXiv CLI Rendering",
        authors=[Author(name="Alice"), Author(name="Bob"), Author(name="Carol"), Author(name="Dave")],
        summary=summary,
        published_date=datetime(2024, 1, 1),
        updated_date=datetime(2024, 1, 2),
        categories=["cs.AI", "cs.LG", "stat.ML", "cs.IR"],
        pdf_url="https://arxiv.org/pdf/2301.12345.pdf",
        abs_url="https://arxiv.org/abs/2301.12345",
    )


def test_print_papers_plain_wraps(monkeypatch, capsys):
    monkeypatch.setattr(formatter, "_terminal_width", lambda: 48)
    paper = _sample_paper(summary="s")
    long_title = "Modern Techniques for Rendering Command Line Interfaces in Research Tools"
    paper = Paper(
        id=paper.id,
        title=long_title,
        authors=paper.authors,
        summary=paper.summary,
        published_date=paper.published_date,
        updated_date=paper.updated_date,
        categories=paper.categories,
        pdf_url=paper.pdf_url,
        abs_url=paper.abs_url,
    )

    formatter.print_papers([paper], plain=True, no_truncate=True)
    output = capsys.readouterr().out.strip()
    lines = [line for line in output.splitlines() if line.strip()]
    assert len(lines) >= 2  # wrapped to multiple lines
    assert paper.id in output
    assert "Rendering" in output


def test_print_paper_details_plain_summary_wraps(monkeypatch, capsys):
    monkeypatch.setattr(formatter, "_terminal_width", lambda: 60)
    summary = "Lorem ipsum dolor sit amet, consectetur adipiscing elit. Pellentesque habitant morbi tristique senectus."
    paper = _sample_paper(summary=summary)

    formatter.print_paper_details(paper, plain=True, no_truncate=False)
    output = capsys.readouterr().out
    assert "Summary:" in output
    summary_block_start = output.index("Summary:")
    assert "\n" in output[summary_block_start: summary_block_start + 160]


def test_print_download_results_plain_status_markers(capsys):
    results = {
        "pdf": "/tmp/paper.pdf",
        "latex": {"status": "error", "message": "timeout"},
    }
    formatter.print_download_results(results, plain=True)
    output = [line.strip() for line in capsys.readouterr().out.strip().splitlines() if line.strip()]
    assert output[0] == "[OK] pdf: /tmp/paper.pdf"
    assert output[1] == "[X] latex: timeout"


def test_print_download_results_rich_status_labels(monkeypatch):
    buffer = io.StringIO()
    console = Console(file=buffer, force_terminal=True, width=72, color_system="standard")
    monkeypatch.setattr(formatter, "_console", lambda plain: console)
    monkeypatch.setattr(formatter, "_terminal_width", lambda: 72)

    results = {
        "pdf": "/tmp/paper.pdf",
        "latex": {"status": "error", "message": "failed"},
        "meta": {"status": "skipped", "path": "/tmp/meta.json"},
    }
    formatter.print_download_results(results, plain=False)
    output = buffer.getvalue()
    assert "SUCCESS" in output
    assert "FAILED" in output
    assert "SKIPPED" in output
    assert "meta.json" in output

