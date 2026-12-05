"""Registry of resource kinds; display names live in ui/names.py."""

from dataclasses import dataclass


@dataclass(frozen=True)
class ResourceSpec:
    """A resource kind; raw resources come from deposits, the rest from processors."""

    kind: str
    raw: bool


_SPECS = (
    ResourceSpec("iron", raw=True),
    ResourceSpec("copper", raw=True),
    ResourceSpec("crystal", raw=True),
    ResourceSpec("coal", raw=True),
    ResourceSpec("steel", raw=False),
    ResourceSpec("wire", raw=False),
    ResourceSpec("electronics", raw=False),
    ResourceSpec("quantum_core", raw=False),
)

RESOURCES = {spec.kind: spec for spec in _SPECS}
