#!/usr/bin/env python3
"""knowledge_graph.py — Lightweight directed knowledge graph with BFS neighborhood lookup."""

from collections import defaultdict, deque
from typing import Dict, List, Set, Tuple


class KnowledgeGraph:
    def __init__(self):
        self._adj: Dict[str, List[Tuple[str, str]]] = defaultdict(list)

    def add_edge(self, source: str, relation: str, target: str) -> None:
        self._adj[source].append((relation, target))

    def neighbors(self, node: str) -> List[Tuple[str, str]]:
        return list(self._adj.get(node, []))

    def related_within(self, start: str, max_hops: int = 2) -> Set[str]:
        visited: Set[str] = {start}
        q = deque([(start, 0)])
        while q:
            cur, depth = q.popleft()
            if depth >= max_hops:
                continue
            for _, nxt in self._adj.get(cur, []):
                if nxt not in visited:
                    visited.add(nxt)
                    q.append((nxt, depth + 1))
        visited.discard(start)
        return visited
