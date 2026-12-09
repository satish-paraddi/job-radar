from companies.adobe import COMPANY as ADOBE
from companies.amazon import COMPANY as AMAZON
from companies.apple import COMPANY as APPLE
from companies.atlassian import COMPANY as ATLASSIAN
from companies.cloudflare import COMPANY as CLOUDFLARE
from companies.datadog import COMPANY as DATADOG
from companies.doordash import COMPANY as DOORDASH
from companies.etsy import COMPANY as ETSY
from companies.goldman_sachs import COMPANY as GOLDMAN_SACHS
from companies.google import COMPANY as GOOGLE
from companies.instacart import COMPANY as INSTACART
from companies.lyft import COMPANY as LYFT
from companies.meta import COMPANY as META
from companies.microsoft import COMPANY as MICROSOFT
from companies.mongodb import COMPANY as MONGODB
from companies.nvidia import COMPANY as NVIDIA
from companies.okta import COMPANY as OKTA
from companies.paypal import COMPANY as PAYPAL
from companies.peloton import COMPANY as PELOTON
from companies.pinterest import COMPANY as PINTEREST
from companies.qualcomm import COMPANY as QUALCOMM
from companies.salesforce import COMPANY as SALESFORCE
from companies.servicenow import COMPANY as SERVICENOW
from companies.snowflake import COMPANY as SNOWFLAKE
from companies.spotify import COMPANY as SPOTIFY
from companies.squarespace import COMPANY as SQUARESPACE
from companies.stripe import COMPANY as STRIPE
from companies.twilio import COMPANY as TWILIO
from companies.uber import COMPANY as UBER
from companies.base import CompanyDefinition

COMPANIES: dict[str, CompanyDefinition] = {
    ADOBE.slug: ADOBE,
    AMAZON.slug: AMAZON,
    APPLE.slug: APPLE,
    ATLASSIAN.slug: ATLASSIAN,
    CLOUDFLARE.slug: CLOUDFLARE,
    DATADOG.slug: DATADOG,
    DOORDASH.slug: DOORDASH,
    ETSY.slug: ETSY,
    GOLDMAN_SACHS.slug: GOLDMAN_SACHS,
    GOOGLE.slug: GOOGLE,
    INSTACART.slug: INSTACART,
    LYFT.slug: LYFT,
    META.slug: META,
    MICROSOFT.slug: MICROSOFT,
    MONGODB.slug: MONGODB,
    NVIDIA.slug: NVIDIA,
    OKTA.slug: OKTA,
    PAYPAL.slug: PAYPAL,
    PELOTON.slug: PELOTON,
    PINTEREST.slug: PINTEREST,
    QUALCOMM.slug: QUALCOMM,
    SALESFORCE.slug: SALESFORCE,
    SERVICENOW.slug: SERVICENOW,
    SNOWFLAKE.slug: SNOWFLAKE,
    SPOTIFY.slug: SPOTIFY,
    SQUARESPACE.slug: SQUARESPACE,
    STRIPE.slug: STRIPE,
    TWILIO.slug: TWILIO,
    UBER.slug: UBER,
}


def get_company(slug: str) -> CompanyDefinition:
    normalized_slug = slug.strip().lower()
    try:
        return COMPANIES[normalized_slug]
    except KeyError as exc:
        supported = ", ".join(sorted(COMPANIES))
        raise ValueError(f"Unsupported company '{slug}'. Supported companies: {supported}") from exc


def list_companies() -> list[str]:
    return sorted(COMPANIES)