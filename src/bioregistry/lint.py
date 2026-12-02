"""Linting functions."""

import click

__all__ = [
    "lint",
]


@click.command()
def lint() -> None:
    """Run the lint commands."""
    import sssom_pydantic

    from .constants import CURATED_MAPPINGS_PATH, CURATED_PAPERS_PATH, METAREGISTRY_PATH
    from .parse_iri import get_preferred_converter
    from .schema.struct import RESOURCE_ALIAS_TO_FIELD
    from .schema_utils import (
        _lint_collection_resources,
        _read_metaregistry,
        read_collections,
        read_contexts,
        read_mappings,
        read_metaregistry,
        read_mismatches,
        read_registry,
        write_collections,
        write_contexts,
        write_metaregistry,
        write_registry,
    )

    # clear LRU caches so if this is run after some functions that update
    # these resources, such as the align() pipeline, they don't get overwritten.
    for read_resource_func in (
        read_registry,
        read_mappings,
        read_metaregistry,
        read_collections,
        read_contexts,
    ):
        read_resource_func.cache_clear()
    # Import here to avoid dependency in the context of
    # web app / Docker
    import pandas as pd

    registry = read_registry()
    mismatches = read_mismatches()
    for resource in registry.values():
        if resource.synonyms:
            resource.synonyms = sorted(set(resource.synonyms))
        if resource.keywords:
            resource.keywords = sorted({k.lower().strip() for k in resource.keywords})

        if resource.publications:
            resource.publications = sorted(resource.publications)
            for publication in resource.publications:
                if publication.doi:
                    publication.doi = publication.doi.strip().lower()
                if publication.pubmed:
                    publication.pubmed = publication.pubmed.strip()
                if publication.pmc:
                    publication.pmc = publication.pmc.strip().upper()
                if publication.arxiv:
                    publication.arxiv = publication.arxiv.strip()

        for provider in resource.providers or []:
            if provider.publications:
                provider.publications = sorted(provider.publications)

        if resource.homepage:
            resource.homepage = resource.homepage.rstrip("/")
        if resource.repository:
            resource.repository = resource.repository.rstrip("/")

        if resource.mappings:
            for external_registry, external_prefixes in mismatches.get(resource.prefix, {}).items():
                if (
                    external_registry in resource.mappings
                    and resource.mappings[external_registry] in external_prefixes
                ):
                    del resource.mappings[external_registry]
                    remapped_key = RESOURCE_ALIAS_TO_FIELD.get(external_registry, external_registry)
                    setattr(resource, remapped_key, None)

            # in case we managed to throw away all mappings
            if resource.mappings is not None and not resource.mappings:
                resource.mappings = None

    write_registry(registry)
    collections = read_collections()
    for collection in collections.values():
        collection.resources = _lint_collection_resources(collection.resources)
    write_collections(collections)
    write_metaregistry(_read_metaregistry(METAREGISTRY_PATH, registry))
    write_contexts(read_contexts())

    converter = get_preferred_converter(stubs=True)
    sssom_pydantic.format(
        CURATED_MAPPINGS_PATH,
        standardize=True,
        error_action="raise",
        converter=converter,
        drop_duplicates=True,
    )

    df = pd.read_csv(CURATED_PAPERS_PATH, sep="\t")
    df["pr_added"] = df["pr_added"].map(lambda x: str(int(x)) if pd.notna(x) else None)
    df = df.sort_values(["pubmed"])
    df.to_csv(CURATED_PAPERS_PATH, index=False, sep="\t")


if __name__ == "__main__":
    lint()
