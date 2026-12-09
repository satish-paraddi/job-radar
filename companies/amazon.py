"""Amazon jobs via the Amazon A to Z search API.

www.amazon.jobs/en/search now redirects to atoz.amazon, whose search page is a client-side
app backed by this JSON endpoint (newest first with sortType RECENT).
"""

import json
import math
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from companies.adapters.common import format_locations, iso_date, load_json
from companies.base import CompanyDefinition

AMAZON_SEARCH_API_URL = "https://atoz.amazon/apis/AmazonJobsJobseekerBFF/api/v1/search/mobile"
AMAZON_JOB_URL = "https://atoz.amazon/en-us/jobs/job/{job_id}"
PAGE_SIZE = 20

SEARCH_FILTERS = (
    {"filterName": "category", "filterValues": ["Software Development"]},
    {"filterName": "scheduleTypeGroup", "filterValues": ["Full Time"]},
    {"filterName": "country", "filterValues": ["USA"]},
    {"filterName": "industryExperience", "filterValues": ["one_to_three_years"]},
    {"filterName": "isManager", "filterValues": ["0"]},
)

EXCLUDED_ROLE_KEYWORDS = (
    "principal",
    "senior",
    "staff",
    "manager",
    "director",
    "lead",
    "sr",
)


def build_search_url(search_url: str, page_num: int) -> str:
    parsed = urlsplit(search_url)
    params = [(k, v) for k, v in parse_qsl(parsed.query) if k != "start"]
    params.append(("start", str((page_num - 1) * PAGE_SIZE)))
    return urlunsplit(parsed._replace(query=urlencode(params)))


async def fetch_page_html(page, runtime_config, url: str) -> str:
    start = int(dict(parse_qsl(urlsplit(url).query)).get("start", "0"))
    print(f"[{runtime_config.slug}] Loading Amazon search API (start {start})")
    body = {
        "size": PAGE_SIZE,
        "start": start,
        "searchParams": {
            "sort": {"sortType": "RECENT", "sortOrder": "DESCENDING"},
            "includeFilters": list(SEARCH_FILTERS),
            "accessLevel": "EXTERNAL",
        },
    }
    response = await page.context.request.post(
        AMAZON_SEARCH_API_URL,
        headers={"accept": "application/json", "content-type": "application/json"},
        data=json.dumps(body),
        timeout=30000,
    )
    if not response.ok:
        raise RuntimeError(f"Amazon search API request failed with status {response.status}")
    return await response.text()


def _format_location(location: dict) -> str:
    parts = (location.get("city"), location.get("countrySubdivision"), location.get("country"))
    return ", ".join(str(part).strip() for part in parts if part)


def parse_jobs(payload: str) -> list[dict]:
    data = load_json(payload) or {}
    jobs = []
    for raw in data.get("searchHits") or []:
        job_id = str(raw.get("jobId") or "").strip()
        title = str(raw.get("title") or "").strip()
        if not job_id or not title:
            continue
        jobs.append(
            {
                "key": job_id,
                "job_id": job_id,
                "title": title,
                "team": str(raw.get("department") or raw.get("team") or "").strip(),
                "location": format_locations(_format_location(loc) for loc in raw.get("locations") or []),
                "posted": iso_date(raw.get("postedDate")),
                "description": "",
                "url": AMAZON_JOB_URL.format(job_id=job_id),
            }
        )
    return jobs


def get_total_results(payload: str) -> int | None:
    total = (load_json(payload) or {}).get("found")
    return total if isinstance(total, int) else None


def get_total_pages(payload: str) -> int | None:
    total = get_total_results(payload)
    return max(1, math.ceil(total / PAGE_SIZE)) if total is not None else None


COMPANY = CompanyDefinition(
    slug="amazon",
    display_name="Amazon",
    default_search_url=f"{AMAZON_SEARCH_API_URL}?start=0",
    default_max_pages=2,
    default_full_scrape_max_pages=60,
    wait_selectors=(),
    build_search_url=build_search_url,
    fetch_page_html=fetch_page_html,
    parse_jobs=parse_jobs,
    get_total_pages=get_total_pages,
    get_total_results=get_total_results,
    excluded_role_keywords=EXCLUDED_ROLE_KEYWORDS,
)
