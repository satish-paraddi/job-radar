from companies.adapters.ashby import make_ashby_company

COMPANY = make_ashby_company(
    slug="snowflake",
    display_name="Snowflake",
    board_name="snowflake",
    # Keeps out "Solution Engineering" (pre-sales) and other non-engineering departments.
    departments=("Engineering",),
)
