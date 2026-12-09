"""Ashby job boards via the public posting API (all jobs in a single response)."""

from companies.adapters.common import (
    DEFAULT_EXCLUDED_ROLE_KEYWORDS,
    DEFAULT_EXCLUDED_TITLE_PHRASES,
    format_locations,
    is_engineering_title,
    iso_date,
    load_json,
)
from companies.base import CompanyDefinition


def _country(location: dict) -> str:
    return str(((location.get("address") or {}).get("postalAddress") or {}).get("addressCountry") or "")


def make_ashby_company(
    *,
    slug: str,
    display_name: str,
    board_name: str,
    departments: tuple[str, ...] = (),
    excluded_role_keywords: tuple[str, ...] = DEFAULT_EXCLUDED_ROLE_KEYWORDS,
    excluded_title_phrases: tuple[str, ...] = DEFAULT_EXCLUDED_TITLE_PHRASES,
) -> CompanyDefinition:
    """Keeps listed US jobs with engineering titles, optionally limited to `departments`."""
    api_url = f"https://api.ashbyhq.com/posting-api/job-board/{board_name}"

    def build_search_url(search_url: str, page_num: int) -> str:
        return search_url

    async def fetch_page_html(page, runtime_config, url: str) -> str:
        print(f"[{runtime_config.slug}] Loading Ashby API: {url}")
        response = await page.context.request.get(url, headers={"accept": "application/json"}, timeout=60000)
        if not response.ok:
            raise RuntimeError(f"{display_name} Ashby API request failed with status {response.status}")
        return await response.text()

    def parse_jobs(payload: str) -> list[dict]:
        data = load_json(payload) or {}
        jobs = []
        for raw in data.get("jobs") or []:
            job_id = str(raw.get("id") or "").strip()
            title = str(raw.get("title") or "").strip()
            if not job_id or not raw.get("isListed", True) or not is_engineering_title(title):
                continue
            if departments and raw.get("department") not in departments:
                continue
            locations = [raw, *(raw.get("secondaryLocations") or [])]
            us_labels = [str(loc.get("location") or "") for loc in locations if _country(loc) == "United States"]
            if not us_labels:
                continue
            jobs.append(
                {
                    "key": job_id,
                    "job_id": job_id,
                    "title": title,
                    "team": str(raw.get("team") or raw.get("department") or "").strip(),
                    "location": format_locations(us_labels),
                    "posted": iso_date(raw.get("publishedAt")),
                    "description": "",
                    "url": str(raw.get("jobUrl") or "").strip(),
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
