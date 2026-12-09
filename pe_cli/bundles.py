"""Curated role bundles used by the offline CLI.

Bundles are starting points, not reading assignments. Membership is based on
the curated lists in ``docs/role-bundles.md`` and uses stable topic IDs only.
"""

from __future__ import annotations

from typing import TypedDict


class Bundle(TypedDict):
    summary: str
    topics: list[int]


ROLE_BUNDLES: dict[str, Bundle] = {
    "backend": {
        "summary": "API/service correctness, failure handling, and deploy safety",
        "topics": [
            1, 2, 3, 10, 11, 12, 14, 25, 26, 28, 44, 56, 57, 58, 59, 61, 63, 66,
            78, 79, 80,
        ],
    },
    "sre": {
        "summary": "Detection, rollouts, recovery, and incident follow-through",
        "topics": [
            51, 52, 53, 55, 56, 57, 58, 61, 62, 63, 64, 65, 66, 83, 84, 85, 86,
            87, 109, 110, 111,
        ],
    },
    "platform": {
        "summary": "Delivery pipeline, cluster, and infrastructure lifecycle",
        "topics": [
            6, 7, 8, 45, 46, 47, 48, 51, 52, 53, 54, 55, 104, 105, 106, 107, 108,
        ],
    },
    "incident": {
        "summary": "Severity, communication, and learning from failure",
        "topics": [62, 63, 65, 109, 110, 111],
    },
    "security": {
        "summary": "Identity, encryption, boundary controls, and injection classes",
        "topics": list(range(67, 81)),
    },
    "ai": {
        "summary": "Reliability and cost controls for production LLM/RAG systems",
        "topics": [
            1, 2, 11, 12, 14, 15, 20, 21, 44, 56, 58, 61, 62, 63, 67, 88, 90,
        ],
    },
    "database": {
        "summary": "Schema, query, concurrency, and data-lifecycle work",
        "topics": [
            25, 26, 27, 28, 29, 30, 31, 32, 36, 37, 38, 39, 40, 81, 82,
        ],
    },
    "performance": {
        "summary": "Measure first, then bound and optimize the slow path",
        "topics": [2, 25, 26, 27, 44, 49, 89, 90, 91, 92, 93, 94],
    },
    "network": {
        "summary": "Traffic path, naming, protocols, and API contracts",
        "topics": [3, 4, 5, 9, 48, 49, 97, 98, 99, 100, 101, 102],
    },
    "manager": {
        "summary": "Incident command, SLO trade-offs, and organizational learning",
        "topics": [62, 63, 65, 109, 110, 111],
    },
}


class BundleError(ValueError):
    """Raised when a requested role bundle does not exist."""


def get_bundle(name: str) -> Bundle:
    key = name.strip().lower()
    try:
        return ROLE_BUNDLES[key]
    except KeyError as exc:
        available = ", ".join(sorted(ROLE_BUNDLES))
        raise BundleError(
            f"unknown role bundle {name!r}; choose one of: {available}"
        ) from exc
