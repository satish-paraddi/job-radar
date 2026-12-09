"""Etsy jobs from the server-rendered engineering listing on careers.etsy.com.

The listing is a single page (~20 roles) and cards carry no job ID or date, so the job's
URL slug (which ends in its location, e.g. "...-brooklyn-new-york-united-states") is the key.
"""

import re

from bs4 import BeautifulSoup

from companies.adapters.common import (
    DEFAULT_EXCLUDED_ROLE_KEYWORDS,
    DEFAULT_EXCLUDED_TITLE_PHRASES,
    is_engineering_title,
)
from companies.base import CompanyDefinition

ETSY_SEARCH_URL = "https://careers.etsy.com/jobs/search/engineering"
_JOB_LINK_RE = re.compile(r"^https://careers\.etsy\.com/jobs/(?P<slug>(?!search\b)[a-z0-9-]+)$")


def build_search_url(search_url: str, page_num: int) -> str:
    return search_url


def parse_jobs(html: str) -> list[dict]:
    soup = BeautifulSoup(html, "lxml")
    jobs = []
    seen_slugs = set()
    for card in soup.select(".job-search-results-card-body"):
        link = card.select_one(".job-search-results-card-title a[href]")
        match = _JOB_LINK_RE.match(link["href"]) if link else None
        if not match:
            continue
        slug = match.group("slug")
        title = link.get_text(" ", strip=True)
        if slug in seen_slugs or not slug.endswith("-united-states") or not is_engineering_title(title):
            continue
        seen_slugs.add(slug)
        location = card.select_one(".job-component-location span")
        department = card.select_one(".job-component-department span")
        jobs.append(
            {
                "key": slug,
                "job_id": slug,
                "title": title,
                "team": department.get_text(" ", strip=True) if department else "",
                "location": location.get_text(" ", strip=True) if location else "",
                "posted": "",
                "description": "",
                "url": link["href"],
            }
        )
    return jobs


def get_total_results(html: str) -> int | None:
    return len(parse_jobs(html))


def get_total_pages(html: str) -> int | None:
    return 1


COMPANY = CompanyDefinition(
    slug="etsy",
    display_name="Etsy",
    default_search_url=ETSY_SEARCH_URL,
    default_max_pages=1,
    default_full_scrape_max_pages=1,
    wait_selectors=(".job-search-results-card-title a",),
    build_search_url=build_search_url,
    parse_jobs=parse_jobs,
    get_total_pages=get_total_pages,
    get_total_results=get_total_results,
    excluded_role_keywords=DEFAULT_EXCLUDED_ROLE_KEYWORDS,
    excluded_title_phrases=DEFAULT_EXCLUDED_TITLE_PHRASES,
)
