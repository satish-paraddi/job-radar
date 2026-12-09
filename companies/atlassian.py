"""Atlassian jobs via the careers listings endpoint (every job in one JSON list, no date)."""

from companies.adapters.common import (
    DEFAULT_EXCLUDED_ROLE_KEYWORDS,
    DEFAULT_EXCLUDED_TITLE_PHRASES,
    format_locations,
    is_engineering_title,
    load_json,
)
from companies.base import CompanyDefinition

ATLASSIAN_LISTINGS_URL = "https://www.atlassian.com/endpoint/careers/listings"
# "Graduates" and "Interns" hold the new-grad engineering roles.
CATEGORIES = {"Engineering", "Graduates", "Interns"}


def _is_us_location(label: str) -> bool:
    # Labels look like "Austin - United States -   Austin, Texas 78702 United States".
    return "United States" in label or label.startswith("Remote - Americas")


def build_search_url(search_url: str, page_num: int) -> str:
    return search_url


async def fetch_page_html(page, runtime_config, url: str) -> str:
    print(f"[{runtime_config.slug}] Loading Atlassian listings: {url}")
    response = await page.context.request.get(url, headers={"accept": "application/json"}, timeout=60000)
    if not response.ok:
        raise RuntimeError(f"Atlassian listings request failed with status {response.status}")
    return await response.text()


def parse_jobs(payload: str) -> list[dict]:
    data = load_json(payload)
    jobs = []
    for raw in data if isinstance(data, list) else []:
        job_id = str(raw.get("id") or "").strip()
        title = str(raw.get("title") or "").strip()
        if not job_id or raw.get("category") not in CATEGORIES or not is_engineering_title(title):
            continue
        us_locations = [loc.split(" - ")[0].strip() for loc in raw.get("locations") or [] if _is_us_location(loc)]
        if not us_locations:
            continue
        jobs.append(
            {
                "key": job_id,
                "job_id": job_id,
                "title": title,
                "team": str(raw.get("category") or ""),
                "location": format_locations(us_locations),
                "posted": "",
                "description": "",
                "url": str((raw.get("portalJobPost") or {}).get("portalUrl") or raw.get("applyUrl") or "").strip(),
            }
        )
    return jobs


def get_total_results(payload: str) -> int | None:
    return len(parse_jobs(payload)) if load_json(payload) is not None else None


def get_total_pages(payload: str) -> int | None:
    return 1


COMPANY = CompanyDefinition(
    slug="atlassian",
    display_name="Atlassian",
    default_search_url=ATLASSIAN_LISTINGS_URL,
    default_max_pages=1,
    default_full_scrape_max_pages=1,
    wait_selectors=(),
    build_search_url=build_search_url,
    fetch_page_html=fetch_page_html,
    parse_jobs=parse_jobs,
    get_total_pages=get_total_pages,
    get_total_results=get_total_results,
    excluded_role_keywords=DEFAULT_EXCLUDED_ROLE_KEYWORDS,
    excluded_title_phrases=DEFAULT_EXCLUDED_TITLE_PHRASES,
    allow_empty_results=True,
)
