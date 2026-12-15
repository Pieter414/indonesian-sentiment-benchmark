"""Overlap audits for source groups, translations, and derived variants."""

from collections import defaultdict

from ..schemas import Gold


def connected_groups(rows: list[Gold]) -> list[list[Gold]]:
    """Keep sources linked by any shared thread together in resamples."""
    parent = {row.source_group: row.source_group for row in rows}
    thread_source = {}

    def root(group: str) -> str:
        while group != parent[group]:
            parent[group] = parent[parent[group]]
            group = parent[group]
        return group

    for row in rows:
        if row.thread_id:
            first = thread_source.setdefault(row.thread_id, row.source_group)
            parent[root(row.source_group)] = root(first)
    groups = defaultdict(list)
    for row in rows:
        groups[root(row.source_group)].append(row)
    return list(groups.values())
