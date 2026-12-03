"""Code for standardizing permissive licenses.

Could be extended later for non-permissive information as well as using vocabularies
like SPDX for storing synonyms.
"""

from __future__ import annotations

from collections.abc import Mapping
from functools import lru_cache

from tqdm import tqdm

__all__ = [
    "LICENSES",
    "REVERSE_LICENSES",
    "get_spdx_ids",
    "standardize_license",
]


@lru_cache
def get_spdx_ids() -> set[str]:
    """Get SPDX IDs via PyOBO."""
    try:
        import pyobo
    except ImportError:
        return set()
    return pyobo.get_ids("spdx")  # type:ignore[no-any-return]


SEEN: set[str] = set()


def standardize_license(license_str: str | None, *, passthrough: bool = True) -> str | None:
    """Standardize a license string."""
    if license_str is None or not license_str.strip():
        return None
    license_str = license_str.strip().rstrip("/")
    if not license_str:
        return None
    if license_str.lower() in UNSPECIFIED:
        return None
    if license_str in get_spdx_ids():
        return license_str
    if (
        license_str not in LICENSES
        and not license_str.startswith("http")
        and license_str not in SEEN
    ):
        SEEN.add(license_str)
        tqdm.write(f"unknown license: {license_str}")

    if license_str in LICENSES:
        return LICENSES[license_str]
    if passthrough:
        return license_str
    return None


UNSPECIFIED = {
    "https://creativecommons.org/licenses/unspecified",
    "other",
    "copyrights",
    "copyright",
}

#: https://creativecommons.org/licenses/by/4.0/
CC_BY_4 = "CC-BY-4.0"
#: https://creativecommons.org/licenses/by-sa/4.0/
CC_BY_SA_4 = "CC-BY-SA-4.0"
#: https://creativecommons.org/licenses/by-nd/4.0/
CC_BY_ND_4 = "CC-BY-ND-4.0"
#: https://creativecommons.org/licenses/by-nc-sa/4.0/
CC_BY_NC_SA_4 = "CC-BY-NC-SA-4.0"
#: http://creativecommons.org/licenses/by-nc/4.0
CC_BY_NC_4 = "CC-BY-NC-4.0"
#: http://creativecommons.org/licenses/by-nc-sa/2.5
CC_BY_NC_SA_25 = "CC-BY-NC-SA-2.5"
#: http://creativecommons.org/licenses/by-nc/2.5
CC_BY_NC_25 = "CC-BY-NC-SA-2.5"

CC_BY_UNSPECIFIED = "CC-BY"
CC_BY_SA_UNSPECIFIED = "CC-BY-SA"
CC_BY_NC_UNSPECIFIED = "CC-BY-NC"
CC_UNSPECIFIED = "CC"
BSD_UNSPECIFIED = "BSD"
APACHE_UNSPECIFIED = "Apache"

##########################
# PUBLIC DOMAIN LICENSES #
##########################

#: https://creativecommons.org/publicdomain/zero/1.0/
CC_0 = "CC0-1.0"

#: https://creativecommons.org/publicdomain/mark/1.0/
CC_MARK = "CC-PDM-1.0"

###################
# LEGACY LICENSES #
###################

#: https://creativecommons.org/licenses/by/3.0/
CC_BY_3 = "CC-BY-3.0"
#: http://creativecommons.org/licenses/by-nd/3.0
CC_BY_ND_3 = "CC-BY-ND-3.0"
#: http://creativecommons.org/licenses/by-nc-sa/3.0
CC_BY_NC_SA_3 = "CC-BY-NC-SA-3.0"
#: http://creativecommons.org/licenses/by-nc-nd/3.0
CC_BY_NC_ND_3 = "CC-BY-NC-ND-3.0"
#: http://creativecommons.org/licenses/by-nc-nd/4.0
CC_BY_NC_ND_4 = "CC-BY-NC-ND-4.0"

#: http://creativecommons.org/licenses/by-sa/3.0
CC_BY_SA_3 = "CC-BY-SA-3.0"
#: http://creativecommons.org/licenses/by-nc/3.0
CC_BY_NC_3 = "CC-BY-NC-3.0"

#: https://creativecommons.org/licenses/by/2.0/
CC_BY_2 = "CC-BY-2.0"
#: https://creativecommons.org/licenses/by-nc-sa/2.0/
CC_BY_NC_SA_2 = "CC-BY-NC-SA-2.0"

#: https://creativecommons.org/licenses/by-sa/2.0/
CC_BY_SA_2 = "CC-BY-SA-2.0"

#: https://creativecommons.org/licenses/by/1.0/
CC_BY_1 = "CC-BY-1.0"

#: https://opensource.org/licenses/W3C
W3C = "W3C"

CC_BY_3_IGO = "CC-BY-3.0-IGO"

#: https://creativecommons.org/licenses/by/2.5/
CC_BY_25 = "CC-BY-2.5"

#: A mapping from SPDX identifiers to external
REVERSE_LICENSES: Mapping[str | None, list[str]] = {
    None: ["None", "license", "unspecified"],
    "CC-BY-2.5": [
        "CC BY 2.5",
        "CC-BY-2.5",
        "https://creativecommons.org/licenses/by/2.5/",
        "https://creativecommons.org/licenses/by/2.5/dk",
    ],
    CC_BY_NC_SA_25: [
        CC_BY_NC_SA_25,
        "CC BY-NC-SA 2.5",
        "http://creativecommons.org/licenses/by-nc-sa/2.5/deed.en",
    ],
    CC_BY_NC_25: [
        CC_BY_NC_25,
        "http://creativecommons.org/licenses/by-nc/2.5",
        "http://creativecommons.org/licenses/by-nc/2.5/deed.en",
    ],
    "CC-BY-3.0-IGO": [
        CC_BY_3_IGO,
        "https://spdx.org/licenses/CC-BY-3.0-IGO.html",
        "https://spdx.org/licenses/CC-BY-3.0-IGO",
        "https://creativecommons.org/licenses/by/3.0/igo/legalcode",
        "https://creativecommons.org/licenses/by/3.0/igo",
    ],
    "BSD-3-Clause": [
        "BSD-3-Clause",
        "BSD-3",
        "The 3-Clause BSD License",
        "https://github.com/BrickSchema/brick/blob/master/LICENSE",
    ],
    "PDDL-1.0": [
        "PDDL-1.0",
        "pddl 1.0",
        "Open Data Commons Public Domain Dedication and License (PDDL) v1.0",
        "http://www.opendatacommons.org/licenses/pddl/1.0/",
    ],
    "W3C": [
        W3C,
        "W3C Software and Document license - 2002 version",
        "http://www.w3.org/Consortium/Legal/2002/copyright-software-20021231.html",
        "https://spdx.org/licenses/W3C.html",
        "https://spdx.org/licenses/W3C",
    ],
    "W3C-20150513": [
        "W3C-20150513",
        "W3C Software and Document Notice and License",
        "http://www.opensource.org/licenses/W3C",
        "https://www.w3.org/Consortium/Legal/2015/doc-license",
        "https://www.w3.org/Consortium/Legal/2015/copyright-software-and-document",
    ],
    "W3C-2023": [
        "W3C-2023",
        "https://www.w3.org/copyright/document-license-2023/",
        "https://www.w3.org/copyright/document-license-2023",
        "W3C Software and Document license - 2023 version",
    ],
    "CC-BY-1.0": [
        "CC-BY-1.0",
        "CC BY 1.0",
        "Attribution 1.0 Generic (CC BY 1.0)",
        "http://creativecommons.org/licenses/by/1.0/",
    ],
    CC_BY_4: [
        "CC-BY-4.0",
        "CC-BY 4.0",
        "CC BY-4.0",
        "CC BY 4.0",  # correct
        "Creative Commons BY 4.0",
        "https://spdx.org/licenses/CC-BY-4.0",
        "https://spdx.org/licenses/CC-BY-4.0.html",
        "https://creativecommons.org/licenses/by/4.0",
        "http://creativecommons.org/licenses/by/4.0",
        "https://creativecommons.org/licenses/by/4.0/",
        "http://creativecommons.org/licenses/by/4.0/",
        "http://creativecommons.org/licenses/by/4.0/legalcode",
        "https://creativecommons.org/licenses/by/4.0/legalcode",
        "url: http://creativecommons.org/licenses/by/4.0",
        (
            "SWO is provided under a Creative Commons Attribution 4.0 International"
            " (CC BY 4.0) license (https://creativecommons.org/licenses/by/4.0/)."
        ),
        "http://purl.org/NET/rdflicense/cc-by4.0",
        "CC-BY 4.0 License",
        "ATTRIBUTION 4.0 INTERNATIONAL (CC BY 4.0)",
        "https://github.com/Onto-Med/GFO/blob/main/LICENSE",
    ],
    "CC-BY-3.0": [
        "CC-BY-3.0",
        "CC-BY 3.0",
        "CC BY 3.0",  # correct
        "http://creativecommons.org/licenses/by/3.0",
        "https://creativecommons.org/licenses/by/3.0",
        "http://creativecommons.org/licenses/by/3.0/",
        "https://creativecommons.org/licenses/by/3.0/",
        "CC-BY 3.0 https://creativecommons.org/licenses/by/3.0",
        "CC-BY version 3.0",
        "https://spdx.org/licenses/CC-BY-3.0",
        "https://spdx.org/licenses/CC-BY-3.0.html",
    ],
    CC_BY_ND_3: [
        "CC BY-ND 3.0",
        "http://creativecommons.org/licenses/by-nd/3.0",
        "https://creativecommons.org/licenses/by-nd/3.0",
    ],
    CC_BY_ND_4: [
        CC_BY_ND_4,
        "CC BY-ND 4.0",
    ],
    CC_BY_2: [
        "CC-BY-2.0",
        "CC-BY 2.0",
        "CC BY 2.0",  # correct
        "http://creativecommons.org/licenses/by/2.0",
        "https://creativecommons.org/licenses/by/2.0",
        "http://creativecommons.org/licenses/by/2.0/",
        "https://creativecommons.org/licenses/by/2.0/",
        "https://spdx.org/licenses/CC-BY-2.0",
        "https://spdx.org/licenses/CC-BY-2.0.html",
    ],
    "CC0-1.0": [
        "CC-0",  # correct
        "CC 0",
        "CC0",
        "CC0-1.0 License",
        "CC-0 1.0 Universal",
        "CC0 1.0 Universal",
        "CC0 1.0",
        "CC-0 1.0",
        "CC0-1.0",
        "http://creativecommons.org/publicdomain/zero/1.0",
        "https://creativecommons.org/publicdomain/zero/1.0",
        "http://creativecommons.org/publicdomain/zero/1.0/",
        "https://creativecommons.org/publicdomain/zero/1.0/",
        "https://spdx.org/licenses/CC0-1.0",
        "https://spdx.org/licenses/CC0-1.0.html",
        "https://creativecommons.org/licenses/CC0",
        "https://creativecommons.org/publicdomain/zero/1.0/deed.en",
        "https://creativecommons.org/publicdomain/zero/1.0/deed.de",
        "Creative Commons Zero v1.0 Universal",
    ],
    CC_MARK: [
        "http://creativecommons.org/publicdomain/mark/1.0",
        "https://creativecommons.org/publicdomain/mark/1.0",
    ],
    CC_BY_SA_4: [
        "CC BY-SA 4.0",
        "CC BY SA 4.0",
        "CC BY 4.0-SA",
        "CC-BY-SA 4.0",
        "CC-BY-SA-4.0",
        "http://creativecommons.org/licenses/by-sa/4.0",
        "https://creativecommons.org/licenses/by-sa/4.0",
    ],
    CC_BY_SA_UNSPECIFIED: [
        "CC-BY-SA",
        "CC BY-SA",  # correct
        "CC-BY SA",
        "CC BY SA",
    ],
    CC_BY_NC_SA_2: [
        "CC-BY-NC-SA-2.0",  # SPDX
        "CC-BY-NC-SA 2.0",
        "CC BY-NC-SA 2.0",  # correct
        "CC BY NC SA 2.0",
        "https://creativecommons.org/licenses/by-nc-sa/2.0",
        "http://creativecommons.org/licenses/by-nc-sa/2.0",
    ],
    CC_BY_SA_2: [
        "https://creativecommons.org/licenses/by-sa/2.0/",
    ],
    "Artistic-2.0": [
        "Artistic License 2.0",
        "http://opensource.org/licenses/Artistic-2.0",
        "https://opensource.org/licenses/Artistic-2.0",
        "http://opensource.org/licenses/Artistic-2.0/",
        "https://opensource.org/licenses/Artistic-2.0/",
    ],
    "hpo": [
        "HPO",
        "hpo",
        "https://hpo.jax.org/app/license",
    ],
    "Apache-2.0": [
        "Apache 2.0 License",
        "Apache License 2.0",
        "LICENSE-2.0",
        "Apache-2.0",
        "www.apache.org/licenses/LICENSE-2.0",
        "http://www.apache.org/licenses/LICENSE-2.0",
        "https://www.apache.org/licenses/LICENSE-2.0",
        "http://www.apache.org/licenses/LICENSE-2.0/",
        "https://www.apache.org/licenses/LICENSE-2.0/",
        "http://purl.org/NET/rdflicense/:APACHE2.0",
    ],
    "GPL-3.0": [
        "GPL-3.0",
        "GPL 3.0",
        "GNU GPL 3.0",
        "https://www.gnu.org/licenses/gpl-3.0.en.html",
        "https://www.gnu.org/licenses/gpl-3.0.en",
        "https://www.gnu.org/licenses/gpl-3.0",
    ],
    "ODbL-1.0": [
        "ODBL",
        "ODbL-1.0",
        "http://opendatacommons.org/licenses/odbl/1.0",
        "https://opendatacommons.org/licenses/odbl/1.0",
    ],
    CC_BY_NC_SA_3: [
        "CC BY-NC-SA 3.0",
        "http://creativecommons.org/licenses/by-nc-sa/3.0",
        "https://creativecommons.org/licenses/by-nc-sa/3.0",
    ],
    CC_BY_NC_SA_4: [
        CC_BY_NC_SA_4,
        "CC-BY-NC-SA 4.0",
        "CC BY-NC-SA 4.0",
        "http://creativecommons.org/licenses/by-nc-sa/4.0",
        "https://creativecommons.org/licenses/by-nc-sa/4.0",
    ],
    CC_BY_SA_3: [
        CC_BY_SA_3,
        "CC BY-SA 3.0",
        "http://creativecommons.org/licenses/by-sa/3.0",
        "https://creativecommons.org/licenses/by-sa/3.0",
        "Creative Commons Attribution-ShareAlike 3.0 Unported License",
    ],
    CC_BY_NC_ND_3: [
        CC_BY_NC_ND_3,
        "http://creativecommons.org/licenses/by-nc-nd/3.0",
        "https://creativecommons.org/licenses/by-nc-nd/3.0",
    ],
    CC_BY_NC_ND_4: [CC_BY_NC_ND_4, "CC BY NC-ND 4.0"],
    CC_BY_NC_3: [
        CC_BY_NC_3,
        "http://creativecommons.org/licenses/by-nc/3.0",
        "https://creativecommons.org/licenses/by-nc/3.0",
    ],
    CC_BY_NC_4: [
        CC_BY_NC_4,
        "CC BY-NC 4.0",
        "http://creativecommons.org/licenses/by-nc/4.0",
        "https://creativecommons.org/licenses/by-nc/4.0",
    ],
    CC_BY_UNSPECIFIED: [
        "Creative Commons CC-BY",
        "CC-BY",
        "creative-commons-attribution-license",
    ],
    CC_BY_NC_UNSPECIFIED: [CC_BY_NC_UNSPECIFIED],
    "CC-BY-ND-3.0-IGO": [
        "CC BY-ND 3.0 IGO",
        "CC-BY-ND-3.0-IGO",
    ],
    "MIT": [
        "https://opensource.org/license/mit",
        "MIT",
        "MIT License",
        "MIT license",
    ],
    "Unlicense": [
        "Unlicense",
        "The Unlicense",
    ],
    CC_UNSPECIFIED: [
        "CC_UNSPECIFIED",
        "CC",
        "https://creativecommons.org/licenses/",
        "creative commons",
        "Creative Commons Attribution License",
    ],
    BSD_UNSPECIFIED: [
        BSD_UNSPECIFIED,
    ],
    "GPL-3.0-only": ["GPL-3.0-only", "GNU General Public License v3.0"],
    "GFDL-1.3": [
        "GFDL-1.3",
        "GNU Free Documentation License Version 1.3",
    ],
    "public-domain": [
        "Public Domain",
        "public domain",
        "public-domain",
    ],
    APACHE_UNSPECIFIED: [
        APACHE_UNSPECIFIED,
        "Apache License",
        "http://www.apache.org/licenses/",
    ],
}

NONSTANDARD = {
    "hpo",
    "CC-BY-ND-3.0-IGO",
    CC_BY_SA_UNSPECIFIED,
    CC_BY_UNSPECIFIED,
    CC_BY_NC_UNSPECIFIED,
    CC_UNSPECIFIED,
    BSD_UNSPECIFIED,
    APACHE_UNSPECIFIED,
    "public-domain",
    "W3C-2023",
}

LICENSES: Mapping[str, str | None] = {_v: _k for _k, _vs in REVERSE_LICENSES.items() for _v in _vs}
