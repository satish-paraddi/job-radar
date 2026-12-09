"""ServiceNow jobs from careers.servicenow.com.

ServiceNow left SmartRecruiters (its board there is nearly empty) for a server-rendered job
board. Direct HTTP requests get 403, so pages are loaded in the browser and parsed.
"""

import math
import re
from urllib.parse import parse_qsl, urlencode, urljoin, urlsplit, urlunsplit

from bs4 import BeautifulSoup

from companies.adapters.common import DEFAULT_EXCLUDED_ROLE_KEYWORDS, DEFAULT_EXCLUDED_TITLE_PHRASES, format_locations
from companies.base import CompanyDefinition

SERVICENOW_BASE_URL = "https://careers.servicenow.com"
PAGE_SIZE = 20  # The board's fixed page size.
SERVICENOW_SEARCH_URL = f"{SERVICENOW_BASE_URL}/jobs/?" + urlencode(
    {"team": "Engineering, Product, & Tech", "country": "United States of America"}
)
_JOB_LINK_RE = re.compile(r"^/jobs/(?P<job_id>jbr\d+)/")
_TOTAL_RE = re.compile(r"of\s+([\d,]+)\s+matching jobs", re.I)


def build_search_url(search_url: str, page_num: int) -> str:
    parsed = urlsplit(search_url)
    params = [(k, v) for k, v in parse_qsl(parsed.query) if k != "page"]
    if page_num > 1:
        params.append(("page", str(page_num)))
    return urlunsplit(parsed._replace(query=urlencode(params)))


def parse_jobs(html: str) -> list[dict]:
    soup = BeautifulSoup(html, "lxml")
    jobs = []
    seen_ids = set()
    for card in soup.select("div.card-job"):
        link = card.find("a", href=_JOB_LINK_RE)
        if link is None:
            continue
        job_id = _JOB_LINK_RE.match(link["href"]).group("job_id")
        title = link.get_text(" ", strip=True)
        if not title or job_id in seen_ids:
            continue
        seen_ids.add(job_id)
        locations = [item.get_text(" ", strip=True) for item in card.select(".job-location-item")]
        jobs.append(
            {
                "key": job_id,
                "job_id": job_id,
                "title": title,
                "team": "",
                "location": format_locations(locations),
                "posted": "",
                "description": "",
                "url": urljoin(SERVICENOW_BASE_URL, link["href"]),
            }
        )
    return jobs


def get_total_results(html: str) -> int | None:
    match = _TOTAL_RE.search(BeautifulSoup(html, "lxml").get_text(" ", strip=True))
    return int(match.group(1).replace(",", "")) if match else None


def get_total_pages(html: str) -> int | None:
    total = get_total_results(html)
    return max(1, math.ceil(total / PAGE_SIZE)) if total is not None else None


COMPANY = CompanyDefinition(
    slug="servicenow",
    display_name="ServiceNow",
    default_search_url=SERVICENOW_SEARCH_URL,
    # Cards carry no posting date and the board's order isn't strictly newest-first,
    # so scan all ~8 pages of US engineering roles each run.
    default_max_pages=10,
    default_full_scrape_max_pages=20,
    wait_selectors=("div.card-job a[href^='/jobs/jbr']", "text=matching jobs"),
    build_search_url=build_search_url,
    parse_jobs=parse_jobs,
    get_total_pages=get_total_pages,
    get_total_results=get_total_results,
    excluded_role_keywords=DEFAULT_EXCLUDED_ROLE_KEYWORDS,
    excluded_title_phrases=DEFAULT_EXCLUDED_TITLE_PHRASES,
)
