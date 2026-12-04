"""Validation command line interface."""

from __future__ import annotations

import click

__all__ = [
    "validate",
]

RELAX_OPTION = click.option("--relax", is_flag=True)
CONTEXT_OPTION = click.option(
    "--context",
    help="The Bioregistry context, e.g., obo. If none given, uses the default Bioregistry context.",
)
PREFERRED_OPTION = click.option(
    "--use-preferred",
    is_flag=True,
    help="If true, use preferred prefixes instead of normalized ones. If a context is given, this is disregarded.",
)
FORMAT_OPTION = click.option(
    "--tablefmt",
    type=click.Choice(["github", "rst"]),
    help="The table format to use with the `tabulate` package.",
)


@click.group()
def validate() -> None:
    """Validate data with the Bioregistry."""


@validate.command()
@click.argument("location")
@RELAX_OPTION
@CONTEXT_OPTION
@PREFERRED_OPTION
@FORMAT_OPTION
def jsonld(
    location: str, relax: bool, use_preferred: bool, context: str | None, tablefmt: str | None
) -> None:
    """Validate a JSON-LD file."""
    from curies.validate import print_diagnostics

    from .io import validate_jsonld

    messages = validate_jsonld(
        location,
        unnormalized_severity="warning" if relax else "error",
        use_preferred=use_preferred,
        context=context,
    )
    print_diagnostics(messages, tablefmt=tablefmt)


@validate.command(name="ttl")
@click.argument("location")
@RELAX_OPTION
@CONTEXT_OPTION
@PREFERRED_OPTION
@FORMAT_OPTION
def validate_turtle(
    location: str, relax: bool, use_preferred: bool, context: str | None, tablefmt: str | None
) -> None:
    """Validate prefixes in a Turtle file (either remove or local).

    For example, you can validate an old version of the chemotion knowledge graph. It
    has the following prefixes:

    @prefix nfdicore: <https://nfdi.fiz-karlsruhe.de/ontology/> . @prefix ns1:
    <http://purls.helmholtz-metadaten.de/mwo/> . @prefix ns2:
    <http://purl.obolibrary.org/obo/chebi/> . @prefix obo:
    <http://purl.obolibrary.org/obo/> . @prefix rdfs:
    <http://www.w3.org/2000/01/rdf-schema#> . @prefix xsd:
    <http://www.w3.org/2001/XMLSchema#> .

    The Bioregistry will error on ``ns1`` and ``ns2`` since they're not standard
    prefixes. Run it like this:

    $ bioregistry validate ttl
    https://github.com/ISE-FIZKarlsruhe/chemotion-kg/raw/4cb5c24af/processing/output_bfo_compliant.ttl

    See follow-up discussion on improving the chemotion-kg using this feedback in
    https://github.com/ISE-FIZKarlsruhe/chemotion-kg/issues/2
    """
    from curies.validate import print_diagnostics

    from .io import validate_ttl

    messages = validate_ttl(
        location,
        unnormalized_severity="warning" if relax else "error",
        use_preferred=use_preferred,
        context=context,
    )
    print_diagnostics(messages, tablefmt=tablefmt)


@validate.command(name="virtuoso")
@click.argument("url")
@RELAX_OPTION
@CONTEXT_OPTION
@PREFERRED_OPTION
@FORMAT_OPTION
def validate_virtuoso(
    url: str, relax: bool, use_preferred: bool, context: str | None, tablefmt: str | None
) -> None:
    """Validate prefixes in a Virtuoso SPARQL server."""
    from curies.validate import print_diagnostics

    from .io import validate_virtuoso

    messages = validate_virtuoso(
        url,
        unnormalized_severity="warning" if relax else "error",
        use_preferred=use_preferred,
        context=context,
    )
    print_diagnostics(messages, tablefmt=tablefmt)


@validate.command(name="linkml")
@click.argument("url")
@RELAX_OPTION
@CONTEXT_OPTION
@PREFERRED_OPTION
@FORMAT_OPTION
def validate_linkml(
    url: str, relax: bool, use_preferred: bool, context: str | None, tablefmt: str | None
) -> None:
    """Validate prefixes in a LinkMK YAML configuration."""
    from curies.validate import print_diagnostics

    from .io import validate_linkml

    messages = validate_linkml(
        url,
        unnormalized_severity="warning" if relax else "error",
        use_preferred=use_preferred,
        context=context,
    )
    print_diagnostics(messages, tablefmt=tablefmt)
