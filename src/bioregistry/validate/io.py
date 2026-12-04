"""Adapters for validating bioregistry."""

from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path
from typing import IO, TYPE_CHECKING, NotRequired, Unpack

from curies import Converter

from . import utils
from .utils import Inputs, Message, Severity, ValidateKwargs, iter_messages

if TYPE_CHECKING:
    from bioregistry import Context, Manager

__all__ = [
    "ValidateBioregistryKwargs",
    "validate_jsonld",
    "validate_linkml",
    "validate_prefix_map",
    "validate_ttl",
    "validate_virtuoso",
]


class ValidateBioregistryKwargs(ValidateKwargs):
    """Keyword arguments for validators, passed to :func:`_get_all_messages`."""

    converter: NotRequired[Converter | None]
    use_preferred: NotRequired[bool]
    context: NotRequired[str | Context | None]


def _process_kwargs(
    **kwargs: Unpack[ValidateBioregistryKwargs],
) -> tuple[Converter, ValidateKwargs]:
    converter = kwargs.pop("converter", None)
    if converter is None:
        converter = _get_converter(
            context=kwargs.pop("context", None),
            use_preferred=kwargs.get("use_preferred", False),
        )
    return converter, kwargs


def _get_all_messages(
    inputs: Inputs,
    *,
    context: str | Context | None = None,
    use_preferred: bool = False,
    unnormalized_severity: Severity | None = None,
    manager: Manager | None = None,
    converter: Converter | None = None,
) -> list[Message]:
    """Get messages for the given inputs."""
    if converter is None:
        converter = _get_converter(context=context, use_preferred=use_preferred, manager=manager)
    return list(
        iter_messages(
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


def validate_virtuoso(url: str, **kwargs: Unpack[ValidateBioregistryKwargs]) -> list[Message]:
    """Validate a Virtuoso SPARQL endpoint's prefix map."""
    converter, inner_kwargs = _process_kwargs(**kwargs)
    return utils.validate_virtuoso(converter, url, **inner_kwargs)


def validate_prefix_map(
    prefix_map: dict[str, str], **kwargs: Unpack[ValidateBioregistryKwargs]
) -> list[Message]:
    """Validate a prefix map."""
    converter, inner_kwargs = _process_kwargs(**kwargs)
    return utils.validate_prefix_map(converter, prefix_map, **inner_kwargs)


def validate_jsonld(
    obj: str | Mapping[str, Mapping[str, str]],
    **kwargs: Unpack[ValidateBioregistryKwargs],
) -> list[Message]:
    """Validate a JSON-LD object."""
    converter, inner_kwargs = _process_kwargs(**kwargs)
    return utils.validate_jsonld(converter, obj, **inner_kwargs)


def validate_ttl(url: str, **kwargs: Unpack[ValidateBioregistryKwargs]) -> list[Message]:
    """Validate a remote Turtle file."""
    converter, inner_kwargs = _process_kwargs(**kwargs)
    return utils.validate_ttl(converter, url, **inner_kwargs)


def validate_linkml(
    path_or_url: str | Path | IO[str], **kwargs: Unpack[ValidateBioregistryKwargs]
) -> list[Message]:
    """Validate a LinkML YAML configuration's prefix map."""
    converter, inner_kwargs = _process_kwargs(**kwargs)
    return utils.validate_linkml(converter, path_or_url, **inner_kwargs)
