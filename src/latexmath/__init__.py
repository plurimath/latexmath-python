"""Shared-PARG raw syntax boundary; typed language models are not provided."""
from __future__ import annotations
from dataclasses import dataclass
from importlib.resources import files
import json

try:  # the wheel's PyO3 extension over the latexmath-rs engine
    from . import _latexmath_native
except ImportError as failure:  # pragma: no cover - a source checkout without maturin build
    _latexmath_native = None

from .errors import ParseError, ModelParseError, ModelRuntimeUnavailable

__version__ = "0.1.0"
DECIMAL_ENTRIES = {".": "dot", ",": "comma", "\u066b": "arabic"}


def _engine():
    if _latexmath_native is None:
        raise ModelRuntimeUnavailable(
            "the native extension is missing; install a platform wheel or build with maturin"
        )
    return _latexmath_native


@dataclass(frozen=True)
class RawParseResult:
    """Normalized grammar shape and declared bindings, not a typed model.

    ``bindings`` preserves the names and shape of the authoritative artifact;
    its ``latex_tree`` carries slice wires with UTF-8 offsets in ``text``.
    """
    source: str
    text: str | None
    decimal: str
    entry: str
    shape: object
    bindings: dict
    label: str | None = None
    labeled: bool = False

    @property
    def tree(self):
        """Legacy raw tree values; native JSON object member order is retained."""
        from .legacy import legacy_tree

        return legacy_tree(self.bindings.get("latex_tree"))


def artifact_info() -> dict:
    """Return packaged source pins without requiring the native engine."""
    return json.loads(files(__package__).joinpath("artifacts/source-pins.json").read_text(encoding="utf-8"))


def _validate(source, decimal):
    if not isinstance(source, str):
        raise TypeError("input must be a str")
    source.encode("utf-8")
    if "\x00" in source:
        raise ValueError("input must not contain NUL")
    if decimal not in DECIMAL_ENTRIES:
        raise ValueError("unsupported decimal marker; expected '.', ',' or '\u066b'")
    return DECIMAL_ENTRIES[decimal]


def _envelope(source, decimal):
    reply = json.loads(_engine().parse_legacy_json(source, decimal))
    if reply.get("ok") is False and isinstance(reply.get("error"), dict):
        raise ParseError(reply["error"], source, reply.get("text") or source)
    return reply


def parse_grammar(text: str, *, decimal: str = ".") -> RawParseResult:
    """Parse already-normalized grammar input; the engine reports its own
    preprocessed text for the boundary."""
    entry = _validate(text, decimal)
    reply = _envelope(text, decimal)
    return RawParseResult(text, reply["text"], decimal, entry, None, reply["bound"])


def parse_raw(source: str, *, decimal: str = ".") -> RawParseResult:
    """Preprocess caller input, then parse at the normalized syntax boundary."""
    entry = _validate(source, decimal)
    reply = _envelope(source, decimal)
    return RawParseResult(source, reply["text"], decimal, entry, None, reply["bound"])


def parse_model_json(source: str, *, decimal: str = ".") -> dict:
    """Return canonical model JSON as a Python dict through the engine's
    portable codec."""
    _validate(source, decimal)
    reply = json.loads(_engine().parse_model_json(source, decimal))
    if reply.get("ok") is False and isinstance(reply.get("error"), dict):
        raise ModelParseError(reply["error"])
    if reply.get("ok") is not True or not isinstance(reply.get("model"), dict):
        raise ModelRuntimeUnavailable("invalid canonical latexmath model payload")
    return reply["model"]


__all__ = ["parse_model_json", "ModelParseError", "ModelRuntimeUnavailable", "parse_raw",
           "parse_grammar", "artifact_info", "RawParseResult", "ParseError", "DECIMAL_ENTRIES"]
