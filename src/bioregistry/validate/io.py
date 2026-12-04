"""Validation tools, with the Bioregistry wired in."""

from __future__ import annotations

from collections.abc import Iterable
from pathlib import Path
from typing import IO, TYPE_CHECKING, Any, NotRequired, Unpack

import curies.validate
from curies import Converter
from curies.api import LocationOr
from curies.validate.utils import Diagnostic, Input, Severity

if TYPE_CHECKING:
    from bioregistry import Context, Manager

__all__ = [
    "ValidateKwargs",
    "validate_jsonld",
    "validate_linkml",
    "validate_prefix_map",
    "validate_ttl",
    "validate_virtuoso",
]


class ValidateKwargs(curies.validate.ValidateKwargs):
    """Keyword arguments for validators, passed to :func:`get_diagnostics`."""

    use_preferred: NotRequired[bool]
    context: NotRequired[str | Context | None]


def _process_kwargs(
    **kwargs: Unpack[ValidateKwargs],
) -> tuple[Converter, curies.validate.ValidateKwargs]:
    converter = _get_converter(
        context=kwargs.pop("context", None),
        use_preferred=kwargs.pop("use_preferred", False),
    )
    return converter, kwargs


def get_diagnostics(
    inputs: Iterable[Input],
    *,
    context: str | Context | None = None,
    use_preferred: bool = False,
    unnormalized_severity: Severity | None = None,
    manager: Manager | None = None,
    converter: Converter | None = None,
) -> list[Diagnostic]:
    """Get diagnostics for the given inputs."""
    if converter is None:
        converter = _get_converter(context=context, use_preferred=use_preferred, manager=manager)
    return list(
        curies.validate.iter_diagnostics(
            converter=converter, inputs=inputs, unnormalized_severity=unnormalized_severity
        )
    )


def _get_converter(
    *,
    context: str | Context | None = None,
    use_preferred: bool = False,
    manager: Manager | None = None,
) -> Converter:
    if context is not None:
        if manager is None:
            from .. import resource_manager

            manager = resource_manager.manager

        converter = manager.get_converter_from_context(context)
    elif use_preferred:
        from bioregistry import get_preferred_converter

        converter = get_preferred_converter(wrap=True)
    else:
        from bioregistry import get_default_converter

        converter = get_default_converter(wrap=True)
    return converter


def validate_virtuoso(url: str, **kwargs: Unpack[ValidateKwargs]) -> list[Diagnostic]:
    """Validate a Virtuoso SPARQL endpoint's prefix map.

    :param url: The URL to the Virtuoso SPARQL endpoint.
    :param context: A Bioregistry context, such as ``obo``. If not provided, uses the
        default context.
    :param use_preferred: If true, use preferred CURIE prefixes

    :returns: A list of diagnostics
    """
    converter, inner_kwargs = _process_kwargs(**kwargs)
    return curies.validate.validate_virtuoso(converter, url, **inner_kwargs)


def validate_prefix_map(
    prefix_map: dict[str, str], **kwargs: Unpack[ValidateKwargs]
) -> list[Diagnostic]:
    """Validate a prefix map.

    :param prefix_map: A prefix map whose keys are CURIE prefixes and values are URI
        prefixes
    :param context: A Bioregistry context, such as ``obo``. If not provided, uses the
        default context.
    :param use_preferred: If true, use preferred CURIE prefixes

    :returns: A list of diagnostics
    """
    converter, inner_kwargs = _process_kwargs(**kwargs)
    return curies.validate.validate_prefix_map(converter, prefix_map, **inner_kwargs)


def validate_jsonld(
    obj: LocationOr[dict[str, Any]], **kwargs: Unpack[ValidateKwargs]
) -> list[Diagnostic]:
    """Validate a JSON-LD object.

    :param obj: The path or URL to a JSON-LD document, or a dictionary containing a
        JSON-LD document
    :param context: A Bioregistry context, such as ``obo``. If not provided, uses the
        default context.
    :param use_preferred: If true, use preferred CURIE prefixes

    :returns: A list of diagnostics
    """
    converter, inner_kwargs = _process_kwargs(**kwargs)
    return curies.validate.validate_jsonld(converter, obj, **inner_kwargs)


def validate_ttl(url: str, **kwargs: Unpack[ValidateKwargs]) -> list[Diagnostic]:
    """Validate a remote Turtle file.

    :param url: The URL to a remote turtle file
    :param context: A Bioregistry context, such as ``obo``. If not provided, uses the
        default context.
    :param use_preferred: If true, use preferred CURIE prefixes

    :returns: A list of diagnostics
    """
    converter, inner_kwargs = _process_kwargs(**kwargs)
    return curies.validate.validate_ttl(converter, url, **inner_kwargs)


def validate_linkml(
    path_or_url: str | Path | IO[str], **kwargs: Unpack[ValidateKwargs]
) -> list[Diagnostic]:
    """Validate a LinkML YAML configuration's prefix map.

    :param path_or_url: The path or URL to a LinkML schema YAML
    :param context: A Bioregistry context, such as ``obo``. If not provided, uses the
        default context.
    :param use_preferred: If true, use preferred CURIE prefixes

    :returns: A list of diagnostics
    """
    converter, inner_kwargs = _process_kwargs(**kwargs)
    return curies.validate.validate_linkml(converter, path_or_url, **inner_kwargs)
