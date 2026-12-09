from companies.adapters.common import DEFAULT_EXCLUDED_TITLE_PHRASES, HARDWARE_TITLE_PHRASES
from companies.adapters.greenhouse import make_greenhouse_company

COMPANY = make_greenhouse_company(
    slug="peloton",
    display_name="Peloton",
    board_token="peloton",
    # Peloton builds its own bikes and treads, so it also posts hardware roles.
    excluded_title_phrases=DEFAULT_EXCLUDED_TITLE_PHRASES + HARDWARE_TITLE_PHRASES,
)
