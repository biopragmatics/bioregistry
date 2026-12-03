"""Export the Bioregistry as a JSKOS concept scheme."""

from __future__ import annotations

import json
import sys
from typing import Any
from unicodedata import normalize

import click

from ..constants import JSKOS_PATH
from ..resource_manager import Manager
from ..resource_manager import manager as default_manager

CONCEPT_SCHEME = "http://www.w3.org/2004/02/skos/core#ConceptScheme"
REGISTRY_URI = "https://bioregistry.io/registry"
JSKOS_CONTEXT = "https://gbv.github.io/jskos/context.json"


def get_jskos(manager: Manager) -> dict[str, Any]:
    """Build a JSKOS concept scheme with a concept for each canonical prefix."""
    if sys.version_info < (3, 12):
        raise RuntimeError("JSKOS export requires Python 3.12 or later.")
    try:
        from jskos import KOS, Concept
    except ImportError as e:
        raise ImportError("Install bioregistry[jskos] to enable JSKOS export.") from e

    prefixes = sorted(manager.registry)
    scheme = KOS(
        id=REGISTRY_URI,
        type=CONCEPT_SCHEME,
        title={"en": "Bioregistry"},
        description={"en": "A registry of identifier prefixes."},
        hasTopConcept=[
            Concept(
                id=f"{REGISTRY_URI}/{prefix}",
                prefLabel={"en": normalize("NFC", manager.registry[prefix].get_name() or prefix)},
            )
            for prefix in prefixes
        ],
    )
    # The library's Python model uses JSON-LD-style identifiers. Export the
    # JSKOS wire names and type array expected by external catalogs.
    return {
        "@context": JSKOS_CONTEXT,
        "uri": scheme.id,
        "type": [scheme.type],
        "prefLabel": scheme.title,
        "definition": {lang: [text] for lang, text in scheme.description.items()},
        "topConcepts": [
            {
                "uri": concept.id,
                "notation": [prefix],
                "prefLabel": concept.preferred_label,
                "inScheme": [{"uri": scheme.id}],
            }
            for prefix, concept in zip(prefixes, scheme.has_top_concept, strict=True)
        ],
    }


def export_jskos() -> None:
    """Write the JSKOS concept scheme to the export directory."""
    try:
        payload = get_jskos(default_manager)
    except (ImportError, RuntimeError) as e:
        raise click.ClickException(str(e)) from e
    JSKOS_PATH.parent.mkdir(parents=True, exist_ok=True)
    JSKOS_PATH.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
