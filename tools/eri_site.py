"""Catalog-wide constants and the navigation links every node carries.

One home for the URLs the generator writes into STAC links and READMEs:
the public base, the repository, the issue tracker, the hosting page and the
data browser route (see the bootstrap skill's catalog-navigation reference).
"""
from __future__ import annotations

import json
from pathlib import Path

from eri_common import PUBLIC_BASE

REPO = "https://github.com/portolan-mirrors/noaa-eri"
ISSUES = REPO + "/issues"
HOSTING = "https://source.coop/portolan-mirrors/noaa-eri"
BROWSER = "https://browser.portolan-sdi.org/#/external/"
CONTACT = "nissim@radiant.earth"
PORTOLAN_SCHEMA = "https://schemas.portolan-sdi.org/portolan/v0.3.0/schema.json"

ROOT_TITLE = "NOAA Emergency Response Imagery"
DATA_DOCS = "https://www.ngs.noaa.gov/RSD/erp.shtml"
REGISTRY_PAGE = "https://registry.opendata.aws/noaa-eri/"
VIEWER_INDEX = "https://storms.ngs.noaa.gov/"
BIG_DATA_GUIDE = ("https://github.com/NOAA-Big-Data-Program/bdp-data-docs/blob/main/NGS/"
                  "NOAA_ER_Pre_Event_Data.pdf")

LICENSE_LINKS = [
    {"rel": "license", "href": REGISTRY_PAGE, "type": "text/html",
     "title": "NOAA Open Data Dissemination terms (Registry of Open Data on AWS, License section)"},
    {"rel": "license", "href": "https://www.usa.gov/government-copyright", "type": "text/html",
     "title": "U.S. government works are not subject to copyright in the United States"},
]

PROVIDERS = [
    {
        "name": "NOAA National Geodetic Survey, Remote Sensing Division",
        "roles": ["producer", "processor"],
        "url": DATA_DOCS,
        "description": "Acquires the emergency response imagery, orthorectifies and tiles it, and publishes it.",
    },
    {
        "name": "NOAA Open Data Dissemination (NODD) on AWS",
        "roles": ["licensor"],
        "url": REGISTRY_PAGE,
        "description": "Serves the imagery from the public bucket s3://noaa-eri-pds (us-east-1) and sets its "
                       "terms of use (the License section of the registry page). This catalog's one host is "
                       "Portolan Mirrors, which serves the metadata; the tiles stay in NOAA's bucket.",
    },
    {
        "name": "Portolan Mirrors",
        "roles": ["host"],
        "url": HOSTING,
        "email": CONTACT,
        "description": "Maintains this catalog's STAC metadata, item indexes, overviews and documentation. "
                       "The imagery stays in NOAA's bucket.",
    },
]


def public_url(rel: str) -> str:
    return f"{PUBLIC_BASE}/{rel}"


def browser_url(rel: str) -> str:
    return BROWSER + public_url(rel).removeprefix("https://")


def nav_links(rel: str) -> list[dict]:
    """The four navigation links of a catalog or collection at path rel."""
    return [
        {"rel": "alternate", "href": browser_url(rel), "type": "text/html", "title": "Open in the data browser"},
        {"rel": "vcs", "href": REPO, "type": "text/html", "title": "Source repository"},
        {"rel": "issues", "href": ISSUES, "type": "text/html", "title": "Report a problem"},
        {"rel": "about", "href": HOSTING, "type": "text/html", "title": "Hosting repository on Source Cooperative"},
    ]


def nav_markdown(rel: str) -> str:
    return (f"[Open in data browser]({browser_url(rel)}) · [Source repository]({REPO}) · "
            f"[Report a problem]({ISSUES}) · [Hosting repository]({HOSTING})")


def dump(path: Path, doc: dict) -> bool:
    """Write JSON if it changed. True when the file was written."""
    text = json.dumps(doc, indent=1, ensure_ascii=False) + "\n"
    if path.exists() and path.read_text() == text:
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    return True


def write_text(path: Path, text: str) -> bool:
    if path.exists() and path.read_text() == text:
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    return True
