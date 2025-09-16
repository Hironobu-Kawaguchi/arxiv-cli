# ArXiv API Specification (CLI Scope)

This project integrates with the public ArXiv API to retrieve paper metadata and assets. The CLI never sends authenticated requests; all interaction happens through the query endpoint documented below.

## Base Endpoint
- URL: `http://export.arxiv.org/api/query`
- Protocol: HTTP GET returning Atom XML
- Rate limit: 1 request every 3 seconds (enforced in `ArXivAPIClient`)
- Timeout: 30 seconds (configurable via `api.timeout`)

## Query Parameters
| Name | Description | Example |
| ---- | ----------- | ------- |
| `search_query` | Search expression combining keywords, authors (`au:`), categories (`cat:`), or date ranges (via `submittedDate:[YYYYMMDDhhmmss TO YYYYMMDDhhmmss]`). | `cat:cs.AI AND deep learning` |
| `start` | Zero-based offset for pagination. | `0` |
| `max_results` | Number of results to return (1–100). Defaults to config `display.max_results`. | `10` |
| `sortBy` | Sort key (`relevance`, `lastUpdatedDate`, `submittedDate`). | `submittedDate` |
| `sortOrder` | Sort direction (`ascending`, `descending`). | `descending` |

The CLI assembles these parameters in `SearchService` using user-supplied flags (`--author`, `--category`, `--from`, `--to`, `--page`, `--page-size`).

## Response Mapping
The Atom feed is parsed into `Paper` models. Relevant fields include:
- `id`: ArXiv identifier (`<id>` element)
- `title`: `<title>`
- `summary`: `<summary>`
- `authors`: `<author><name>` entries
- `published_date` / `updated_date`: `<published>`, `<updated>`
- `categories`: `<category term="...">`
- `pdf_url`: `<link rel="alternate" type="application/pdf">`
- `abs_url`: `<id>` (normalized to https)

Additional metadata (DOI, journal reference, comments) is captured when present and serialized into meta JSON downloads.

## Error Handling
- HTTP ≥ 500: retried up to `api.max_retries` with exponential backoff.
- HTTP 429: raises `RateLimitError`; client sleeps for `Retry-After` header or configured delay.
- Network errors (timeouts, DNS) raise `NetworkError` and surface through CLI friendly messages.
- Parse errors (malformed XML) raise `ParseError`.

## Asset Downloads
- PDF: `https://arxiv.org/pdf/{paper_id}.pdf`
- Source: `https://arxiv.org/e-print/{paper_id}` (fetched through `download_source` with streaming + extraction)
- Metadata JSON: assembled locally from `Paper` fields.

## CLI Usage Notes
Typical workflows:
- Search: `arxiv-cli search run "graph neural networks" --page-size 20 --sort-by submittedDate --sort-order descending`
- Download: `arxiv-cli download run 2401.12345 --format pdf --format meta`

Respect ArXiv's usage policy: avoid tight loops, enable caching (`config storage.cache_dir`), and share contact info in the `User-Agent` if distributing builds.
