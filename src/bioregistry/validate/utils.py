"""Validation utilities."""

from __future__ import annotations

from typing import TYPE_CHECKING, Literal, NotRequired

import click
import curies
from pydantic import BaseModel
from typing_extensions import TypedDict

if TYPE_CHECKING:
    from bioregistry import Context, Manager

__all__ = [
    "Message",
    "Severity",
    "ValidateKwargs",
    "click_write_messages",
    "format_messages",
    "tabulate_messages",
]


Severity = Literal["warning", "error"]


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


def click_write_messages(messages: list[Message], tablefmt: str | None) -> None:
    """Write messages."""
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


class ValidateKwargs(TypedDict):
    """Keyword arguments for validators, passed to :func:`_get_all_messages`."""

    converter: NotRequired[curies.Converter | None]
    use_preferred: NotRequired[bool]
    context: NotRequired[str | Context | None]
    unnormalized_severity: NotRequired[Severity | None]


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


def _get_all_messages(
    inputs: list[tuple[str, str, int | None]],
    *,
    context: str | Context | None = None,
    use_preferred: bool = False,
    unnormalized_severity: Severity | None = None,
    manager: Manager | None = None,
    converter: curies.Converter | None = None,
) -> list[Message]:
    """Get messages for the given inputs."""
    manager = _ensure_manager(manager)

    if converter is None:
        converter = _get_converter(context=context, use_preferred=use_preferred, manager=manager)

    return _get_all_messages_pure(
        inputs, converter=converter, unnormalized_severity=unnormalized_severity
    )


def _get_all_messages_pure(
    inputs: list[tuple[str, str, int | None]],
    *,
    converter: curies.Converter,
    unnormalized_severity: Severity | None = None,
) -> list[Message]:
    """Get messages for the given inputs."""
    # TODO need to implement URI prefix normalization and errors
    messages: list[Message] = []
    for curie_prefix, uri_prefix, line_number in inputs:
        if curie_prefix in converter.get_prefixes():
            suggestions = _get_suggestions(converter, uri_prefix)
            if not suggestions:
                messages.append(
                    Message(
                        line=line_number,
                        prefix=curie_prefix,
                        uri_prefix=uri_prefix,
                        error="unknown CURIE prefix",
                        level="error",
                    )
                )
            else:
                if isinstance(suggestions, curies.Record):
                    solution = (
                        f"Switch to CURIE prefix {suggestions.prefix}, inferred from URI prefix"
                    )
                    level = "warning"
                else:
                    level = "error"
                    if len(suggestions) == 1:
                        solution = f"Consider switching to the more specific CURIE/URI prefix pair {suggestions[0].prefix}: `{suggestions[0].uri_prefix}`"
                    else:
                        solution = "Consider switching one of these more specific CURIE/URI prefix pairs:\n\n"
                        for suggestion in suggestions:
                            solution += f"  {suggestion.prefix}: `{suggestion.uri_prefix}`\n"
                messages.append(
                    Message(
                        line=line_number,
                        prefix=curie_prefix,
                        uri_prefix=uri_prefix,
                        error="unknown CURIE prefix",
                        solution=solution,
                        level=level,
                    )
                )

        else:
            if message := _get_message(
                curie_prefix,
                uri_prefix,
                converter,
                unnormalized_severity=unnormalized_severity,
                line_number=line_number,
            ):
                messages.append(message)

    return messages


def _get_message(
    curie_prefix: str,
    uri_prefix: str,
    converter: curies.Converter,
    *,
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


def _ensure_manager(manager: Manager | None) -> Manager:
    if manager is not None:
        return manager
    from .. import resource_manager

    return resource_manager.manager


def _get_converter(
    *,
    context: str | Context | None = None,
    use_preferred: bool = False,
    manager: Manager,
) -> curies.Converter:
    if context is not None:
        converter = manager.get_converter_from_context(context)
    elif use_preferred:
        from bioregistry import get_preferred_converter

        converter = get_preferred_converter(wrap=True)
    else:
        from bioregistry import get_default_converter

        converter = get_default_converter(wrap=True)
    return converter
