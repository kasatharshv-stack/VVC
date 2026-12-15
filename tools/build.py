#!/usr/bin/env python3
"""Assemble the static pages of www.vvcrealinfra.com.

Each page is `partials/head.html` + `partials/body-<page>.html` + `partials/foot.html`.
Edit the partials, run `python3 tools/build.py`, and commit the regenerated *.html
files at the repository root. No dependencies beyond the standard library.
"""

import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
PARTIALS = ROOT / "tools" / "partials"

NAV_KEYS = ["HOME", "ABOUT", "CAP", "PROJ", "EXEC", "PLANT", "CLIENT", "CONTACT"]
# The Projects trigger is marked current on either of its two pages.
NAV_GROUPS = {"PROJGRP": ("PROJ", "EXEC")}

PAGES = [
    ("index", "HOME",
     "VVC Realinfra Pvt Ltd | Roads, Buildings &amp; Infrastructure in Madhya Pradesh",
     "CRISIL BBB+ rated infrastructure company from Madhya Pradesh. Over Rs. 1,300 crore executed in five financial years across highways, mass housing, green buildings, auditoriums and smart parking."),
    ("about", "ABOUT",
     "About Us | VVC Realinfra Pvt Ltd",
     "VVC Realinfra Private Limited, formerly V.V. Construction, was founded in 2006 and incorporated in 2013. Our journey, leadership, people and vision."),
    ("capabilities", "CAP",
     "Capabilities | VVC Realinfra Pvt Ltd",
     "Roads and highways, mass housing, green buildings, auditoriums, multi-level parking and industrial structural works delivered by VVC Realinfra."),
    ("projects", "PROJ",
     "Projects Completed | VVC Realinfra Pvt Ltd",
     "69 works worth over Rs. 2,338 crore completed by VVC Realinfra across roads, infrastructure, irrigation, buildings, industrial and specialised works."),
    ("projects-under-execution", "EXEC",
     "Projects Under Execution | VVC Realinfra Pvt Ltd",
     "20 works worth over Rs. 1,154 crore under execution by VVC Realinfra, with a further Rs. 233 crore where the company is L1 and the award is awaited."),
    ("equipment", "PLANT",
     "Plant &amp; Equipment | VVC Realinfra Pvt Ltd",
     "A company-owned fleet of 447 units across 44 classes of machinery: hot mix, wet mix and concrete batching plants, pavers, rollers, cranes, transit mixers and a full site testing laboratory."),
    ("clients", "CLIENT",
     "Clients &amp; Partners | VVC Realinfra Pvt Ltd",
     "VVC Realinfra works with MPRDC, MPPWD, GAIL, NBCC, BDA, CPWD and other government bodies, and sub-contracts for L&amp;T, JMC Projects and Sobha Ltd."),
    ("contact", "CONTACT",
     "Contact | VVC Realinfra Pvt Ltd",
     "Contact VVC Realinfra Pvt Ltd at our registered office in Raghogarh, Dist. Guna and corporate offices in Indore and Bhopal."),
]


# --- cost banding -----------------------------------------------------------
# The partials carry the true contract values, which stay in the repository for
# internal reference. Nothing exact is published: every money figure is rounded
# DOWN to the next rung below it and shown with a "+", so each published number
# is a true lower bound rather than the contract value.
LADDER = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 15, 20, 25, 30, 40, 50, 60, 75,
          100, 125, 150, 200, 250, 300, 400, 500, 750, 1000, 1250, 1500, 2000, 2500]

# Revenue and turnover are not contract values, and these two headline totals
# are already published as approximations ("over", "approximately").
KEEP = {2.03, 305.0, 1300.0, 1500.0}

QUALIFIER = re.compile(r"\b(over|approximately|about|more than|around)\s*$", re.I)


def _band(v):
    rungs = [s for s in LADDER if s <= v + 1e-9]
    return format(rungs[-1] if rungs else LADDER[0], ",d")


def band_costs(page):
    """Replace every published money figure with the rung below it."""

    def stat(m):                      # animated counter, e.g. the page-hero stats
        v = float(m.group(2))
        if v in KEEP:
            return m.group(0)
        n = _band(v)
        return (f'<small{m.group(1)}>&#8377;</small>'
                f'<span data-count="{n.replace(",", "")}">{n}</span>'
                f'<small{m.group(3)}>&nbsp;Cr+</small>')

    page = re.sub(r'<small([^>]*)>&#8377;</small>'
                  r'<span data-count="([0-9.]+)">[^<]*</span>'
                  r'<small([^>]*)>&nbsp;Cr\+?</small>', stat, page)

    def cell(m):                      # value column of the works tables
        return f'{m.group(1)}{_band(float(m.group(2).replace(",", "")))}+{m.group(3)}'

    page = re.sub(r'(<td class="works__value"[^>]*>)([0-9,]+(?:\.[0-9]+)?)(</td>)', cell, page)

    def inline(m):                    # "&#8377;106.61 Cr" / "Rs. 2,338 crore"
        v = float(m.group(3).replace(",", ""))
        if v in KEEP:
            return m.group(0)
        plus = "" if QUALIFIER.search(m.group(1)) else "+"
        return f'{m.group(1)}{m.group(2)}{_band(v)}{plus}{m.group(4)}{m.group(5)}'

    return re.sub(r'(.{0,24}?)(&#8377;\s*|Rs\.\s*)([0-9,]+(?:\.[0-9]+)?)(\s*)(Cr\b|crore)',
                  inline, page)


def build():
    head = (PARTIALS / "head.html").read_text()
    foot = (PARTIALS / "foot.html").read_text()

    for name, nav, title, desc in PAGES:
        path = "" if name == "index" else name + ".html"
        page = head.replace("__TITLE__", title)
        page = page.replace("__DESC__", desc)
        page = page.replace("__PATH__", path)
        for key in NAV_KEYS:
            page = page.replace("__NAV_%s__" % key,
                                ' aria-current="page"' if key == nav else "")
        for key, members in NAV_GROUPS.items():
            page = page.replace("__NAV_%s__" % key,
                                ' data-current="true"' if nav in members else "")
        page += (PARTIALS / ("body-%s.html" % name)).read_text()
        page += foot
        page = band_costs(page)

        target = ROOT / (name + ".html")
        target.write_text(page)
        print("built %-18s %6d bytes" % (target.name, target.stat().st_size))


if __name__ == "__main__":
    build()
