"""Lever job boards via the public postings API (all jobs in a single response)."""

from companies.adapters.common import (
    DEFAULT_EXCLUDED_ROLE_KEYWORDS,
    DEFAULT_EXCLUDED_TITLE_PHRASES,
    format_locations,
    is_engineering_title,
    is_us_location,
    iso_date,
    load_json,
)
from companies.base import CompanyDefinition


def _is_us_job(raw: dict, locations: list[str]) -> bool:
    if str(raw.get("country") or "").upper() == "US":
        return True
    return any(is_us_location(location) for location in locations)


def make_lever_company(
    *,
    slug: str,
    display_name: str,
    site: str,
    excluded_role_keywords: tuple[str, ...] = DEFAULT_EXCLUDED_ROLE_KEYWORDS,
    excluded_title_phrases: tuple[str, ...] = DEFAULT_EXCLUDED_TITLE_PHRASES,
) -> CompanyDefinition:
    """Lever has no reliable server-side filters, so jobs are filtered here to
    engineering titles in US locations."""
    api_url = f"https://api.lever.co/v0/postings/{site}?mode=json"

    def build_search_url(search_url: str, page_num: int) -> str:
        return search_url

    async def fetch_page_html(page, runtime_config, url: str) -> str:
        print(f"[{runtime_config.slug}] Loading Lever API: {url}")
        response = await page.context.request.get(url, headers={"accept": "application/json"}, timeout=60000)
        if not response.ok:
            raise RuntimeError(f"{display_name} Lever API request failed with status {response.status}")
        return await response.text()

    def parse_jobs(payload: str) -> list[dict]:
        data = load_json(payload)
        jobs = []
        for raw in data if isinstance(data, list) else []:
            job_id = str(raw.get("id") or "").strip()
            title = str(raw.get("text") or "").strip()
            categories = raw.get("categories") or {}
            locations = [str(loc) for loc in categories.get("allLocations") or [categories.get("location")] if loc]
            if not job_id or not is_engineering_title(title) or not _is_us_job(raw, locations):
                continue
            jobs.append(
                {
                    "key": job_id,
                    "job_id": job_id,
                    "title": title,
                    "team": str(categories.get("team") or categories.get("department") or "").strip(),
                    "location": format_locations(locations),
                    "posted": iso_date(raw["createdAt"] / 1000) if raw.get("createdAt") else "",
                    "description": "",
                    "url": str(raw.get("hostedUrl") or "").strip(),
                }
            )
        return jobs

    def get_total_results(payload: str) -> int | None:
        return len(parse_jobs(payload)) if load_json(payload) is not None else None

    def get_total_pages(payload: str) -> int | None:
        return 1

    return CompanyDefinition(
        slug=slug,
        display_name=display_name,
        default_search_url=api_url,
        default_max_pages=1,
        default_full_scrape_max_pages=1,
        wait_selectors=(),
        build_search_url=build_search_url,
        parse_jobs=parse_jobs,
        get_total_pages=get_total_pages,
        get_total_results=get_total_results,
        fetch_page_html=fetch_page_html,
        excluded_role_keywords=excluded_role_keywords,
        excluded_title_phrases=excluded_title_phrases,
        # A board with no current US engineering openings is legitimate, not a breakage.
        allow_empty_results=True,
    )
