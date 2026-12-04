"""Validation tools, ready to upstream to :mod:`curies`."""

from __future__ import annotations

import json
from collections.abc import Iterable, Mapping
from pathlib import Path
from textwrap import dedent
from typing import IO, Literal, NotRequired, TypeAlias, TypedDict, Unpack, cast

import click
import curies
from pydantic import BaseModel

__all__ = [
    "Inputs",
    "Message",
    "Severity",
    "ValidateKwargs",
    "format_messages",
    "get_linkml_prefix_map",
    "get_virtuoso_prefix_map",
    "iter_messages",
    "print_messages",
    "tabulate_messages",
    "validate_jsonld",
    "validate_linkml",
    "validate_prefix_map",
    "validate_ttl",
    "validate_virtuoso",
]

Severity: TypeAlias = Literal["warning", "error"]
Inputs: TypeAlias = Iterable[tuple[str, str, int | None]]


class Message(BaseModel):
    """A message."""

    prefix: str
    uri_prefix: str
    error: str
    solution: str | None = None
    line: int | None = None
    level: Severity


LEVEL_TO_COLOR = {
    "warning": "yellow",
    "error": "red",
}


def format_messages(messages: list[Message]) -> str:
    """Format messages as a human-readable string."""
    return "\n".join(_spacious_message(message) for message in messages)


def tabulate_messages(messages: list[Message], tablefmt: str = "github") -> str:
    """Format messages into a table using :mod:`tabulate`."""
    from tabulate import tabulate

    rows = [
        (
            message.prefix,
            f"`{message.uri_prefix}`" if tablefmt == "rst" else message.uri_prefix,
            message.error,
            message.solution or "",
        )
        for message in messages
    ]
    return (
        tabulate(rows, headers=["prefix", "uri_prefix", "issue", "solution"], tablefmt=tablefmt)
        + "\n"
    )


def print_messages(messages: list[Message], *, tablefmt: str | None = None) -> None:
    """Print messages to the console using :func:`click.secho`."""
    if tablefmt is None:
        click.secho(format_messages(messages))
    else:
        click.echo(tabulate_messages(messages, tablefmt=tablefmt))
    errors = sum(message.level == "error" for message in messages)
    if errors:
        import sys

        click.secho(f"\nfailed with {errors:,} errors", fg="red")
        sys.exit(1)


def _spacious_message(message: Message) -> str:
    s = ""
    if message.line:
        s += f"[line {message.line}] "

    s += f"{message.prefix}: {message.uri_prefix}\n  "
    s += click.style("issue: " + message.error, fg=LEVEL_TO_COLOR[message.level])

    if message.solution:
        s += click.style("\n  suggestion: " + message.solution, fg="green")
    return s + "\n"


def _get_suggestions(
    converter: curies.Converter, query_uri_prefix: str
) -> list[curies.Record] | curies.Record:
    suggestions = []
    for record in converter.records:
        if query_uri_prefix == record.uri_prefix or query_uri_prefix in record.uri_prefix_synonyms:
            return record
        elif record.uri_prefix.startswith(query_uri_prefix) or any(
            s.startswith(query_uri_prefix) for s in record.uri_prefix_synonyms
        ):
            suggestions.append(record)
    return suggestions


def iter_messages(
    converter: curies.Converter,
    inputs: Inputs,
    *,
    unnormalized_severity: Severity | None = None,
) -> Iterable[Message]:
    """Get messages for the given inputs."""
    # TODO need to implement URI prefix normalization and errors
    for curie_prefix, uri_prefix, line_number in inputs:
        if curie_prefix in converter.get_prefixes():
            yield _get_suggestion_message(
                curie_prefix=curie_prefix,
                uri_prefix=uri_prefix,
                converter=converter,
                line_number=line_number,
            )
        elif message := _get_message(
            curie_prefix,
            uri_prefix,
            converter=converter,
            unnormalized_severity=unnormalized_severity,
            line_number=line_number,
        ):
            yield message


def _get_suggestion_message(
    curie_prefix: str,
    uri_prefix: str,
    *,
    converter: curies.Converter,
    line_number: int | None = None,
) -> Message:
    suggestions = _get_suggestions(converter, uri_prefix)
    if not suggestions:
        return Message(
            line=line_number,
            prefix=curie_prefix,
            uri_prefix=uri_prefix,
            error="unknown CURIE prefix",
            level="error",
        )
    else:
        if isinstance(suggestions, curies.Record):
            solution = f"Switch to CURIE prefix {suggestions.prefix}, inferred from URI prefix"
            level = "warning"
        else:
            level = "error"
            if len(suggestions) == 1:
                solution = f"Consider switching to the more specific CURIE/URI prefix pair {suggestions[0].prefix}: `{suggestions[0].uri_prefix}`"
            else:
                solution = (
                    "Consider switching one of these more specific CURIE/URI prefix pairs:\n\n"
                )
                for suggestion in suggestions:
                    solution += f"  {suggestion.prefix}: `{suggestion.uri_prefix}`\n"
        return Message(
            line=line_number,
            prefix=curie_prefix,
            uri_prefix=uri_prefix,
            error="unknown CURIE prefix",
            solution=solution,
            level=level,
        )


def _get_message(
    curie_prefix: str,
    uri_prefix: str,
    *,
    converter: curies.Converter,
    unnormalized_severity: Severity | None = None,
    line_number: int | None = None,
) -> Message | None:
    norm_prefix = converter.standardize_prefix(curie_prefix, strict=False, passthrough=False)
    if norm_prefix is None:
        return Message(
            prefix=curie_prefix,
            uri_prefix=uri_prefix,
            error="unknown CURIE prefix",
            level="error",
            line=line_number,
        )
    elif norm_prefix != curie_prefix:
        return Message(
            prefix=curie_prefix,
            uri_prefix=uri_prefix,
            error="non-standard CURIE prefix",
            solution=f"Switch to prefix: {norm_prefix}",
            level=unnormalized_severity or "warning",
            line=line_number,
        )
    else:
        return None


#: The SPARQL query to run to get namespace declarations
SHACL_SPARQL_QUERY = dedent("""\
    PREFIX sh: <http://www.w3.org/ns/shacl#>

    SELECT DISTINCT ?prefix ?namespace
    WHERE {
        ?shapesGraph sh:declare [
            sh:prefix ?prefix ;
            sh:namespace ?namespace
        ] .
    }
    ORDER BY ?prefix
""")


def get_sparql_shacl_prefix_map(endpoint: str) -> dict[str, str]:
    """Get all prefixes defined by SHACL."""
    import requests

    res = requests.get(
        endpoint,
        params={"query": SHACL_SPARQL_QUERY},
        headers={"Accept": "application/sparql-results+json"},
        timeout=5,
    )
    rv = {}
    for record in res.json()["results"]["bindings"]:
        rv[record["prefix"]["value"]] = record["namespace"]["value"]
    return rv


def get_linkml_prefix_map(path_or_url: str | Path | IO[str]) -> dict[str, str]:
    """Get the prefix map from a LinkML YAML configuration.

    :param path_or_url: The URL for the LinkML YAML configuration. Examples:

        - https://github.com/HendrikBorgelt/CatCore/raw/refs/heads/main/src/catcore/schema/catcore.yaml
        - https://github.com/mapping-commons/sssom/raw/refs/heads/master/src/sssom_schema/schema/sssom_schema.yaml

    :returns: The prefix map defined in the LinkML configuration
    """
    from pystow.utils import safe_open_yaml

    data = safe_open_yaml(path_or_url)
    return cast(dict[str, str], data["prefixes"])


def _get_jsonld(obj: str | Mapping[str, Mapping[str, str]]) -> dict[str, str]:
    if isinstance(obj, str):
        if obj.startswith(("http://", "https://")):
            import requests

            res = requests.get(obj, timeout=15)
            res.raise_for_status()
            obj = res.json()
        else:
            path = Path(obj).resolve()
            if not path.is_file():
                raise ValueError
            obj = json.loads(path.read_text())

    if not isinstance(obj, dict):
        raise TypeError("data is not a dictionary")
    context_inner = obj.get("@context")
    if context_inner is None:
        raise TypeError("data is missing a @context field")
    if not isinstance(context_inner, dict):
        raise TypeError(f"@context is not a dictionary: {context_inner}")

    # TODO reuse from curies package
    # TODO unpack prefixes with "@prefix": true
    return context_inner


def _get_ttl_inputs(url: str) -> Inputs:
    import requests

    with requests.get(url, stream=True, timeout=15) as res:
        for line_number, line in enumerate(res.iter_lines(decode_unicode=True), start=1):
            if not line.startswith("@"):
                break

            # skip @base, or other
            if not line.startswith("@prefix"):
                continue
            line = line.removeprefix("@prefix ")

            curie_prefix, uri_prefix = line.split(":", 1)
            uri_prefix = uri_prefix.strip().rstrip(".").strip().strip("<>")
            yield curie_prefix, uri_prefix, line_number


def get_virtuoso_prefix_map(url: str) -> dict[str, str]:
    """Get the internal prefix map from a Virtuoso service.

    :param url: The URL for the SPARQL endpoint, for example:

        - https://nfdi4culture.de/sparql
        - https://dbpedia.org/sparql

    :returns: The prefix map returned by the Virtuoso service.
    """
    from bs4 import Tag
    from pystow.utils import get_soup

    if "nsdecl" not in url:
        url = url + "?nsdecl"

    soup = get_soup(url)
    table_body_tag = soup.find("tbody")
    if not isinstance(table_body_tag, Tag):
        raise TypeError(
            f"could not find table body tag, are you sure this is a Virtuoso "
            f"SPARQL endpoint? Error from {url}"
        )
    rv = {left.text: right.text for left, right in table_body_tag.find_all("tr")}
    return rv


class ValidateKwargs(TypedDict):
    """Keyword arguments for validation."""

    unnormalized_severity: NotRequired[Severity | None]


def validate_prefix_map(
    converter: curies.Converter, prefix_map: dict[str, str], **kwargs: Unpack[ValidateKwargs]
) -> list[Message]:
    """Validate a prefix map."""
    inputs: Inputs = ((k, v, None) for k, v in prefix_map.items())
    return list(iter_messages(inputs=inputs, converter=converter, **kwargs))


def validate_jsonld(
    converter: curies.Converter,
    obj: str | Mapping[str, Mapping[str, str]],
    **kwargs: Unpack[ValidateKwargs],
) -> list[Message]:
    """Validate a JSON-LD object."""
    return validate_prefix_map(converter, _get_jsonld(obj), **kwargs)


def validate_ttl(
    converter: curies.Converter, url: str, **kwargs: Unpack[ValidateKwargs]
) -> list[Message]:
    """Validate a remote Turtle file."""
    return list(iter_messages(converter=converter, inputs=_get_ttl_inputs(url), **kwargs))


def validate_virtuoso(
    converter: curies.Converter, url: str, **kwargs: Unpack[ValidateKwargs]
) -> list[Message]:
    """Validate a Virtuoso SPARQL endpoint's prefix map."""
    prefix_map = get_virtuoso_prefix_map(url)
    return validate_prefix_map(converter, prefix_map, **kwargs)


def validate_linkml(
    converter: curies.Converter, path_or_url: str | Path | IO[str], **kwargs: Unpack[ValidateKwargs]
) -> list[Message]:
    """Validate a LinkML YAML configuration's prefix map."""
    prefix_map = get_linkml_prefix_map(path_or_url)
    return validate_prefix_map(converter, prefix_map, **kwargs)
