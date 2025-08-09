from collections import deque, defaultdict
from typing import Dict, Set, List, Iterable, Tuple

class ReferralNetwork:
    """
    Directed acyclic referral network with:
      - no self referrals
      - unique referrer per candidate
      - acyclic guarantee
    """

    def __init__(self):
        # children[u] = set of direct referrals of u
        self.children: Dict[str, Set[str]] = defaultdict(set)
        # parent[v] = u (unique referrer), absent if none
        self.parent: Dict[str, str] = dict()
        # set of all users
        self.nodes: Set[str] = set()

    def add_user(self, user: str) -> None:
        self.nodes.add(user)
        _ = self.children[user]  # ensure key exists

    def add_referral(self, referrer: str, candidate: str) -> bool:
        """
        Add directed edge referrer -> candidate.
        Returns True on success, False if rejected (violates rules).
        """
        # Basic node registration
        self.add_user(referrer)
        self.add_user(candidate)

        # No self-referrals
        if referrer == candidate:
            return False

        # Unique referrer
        if candidate in self.parent:
            return False

        # Prevent adding duplicate edge redundantly
        if candidate in self.children[referrer]:
            # already present (shouldn't happen due to parent), but treat as success
            return True

        # Acyclicity check: ensure referrer not reachable from candidate
        # BFS from candidate: if referrer reachable, adding edge creates cycle
        if self._reachable(candidate, referrer):
            return False

        # Add edge
        self.children[referrer].add(candidate)
        self.parent[candidate] = referrer
        return True

    def _reachable(self, start: str, target: str) -> bool:
        """Return True if target reachable from start (directed)."""
        if start == target:
            return True
        visited = set()
        q = deque([start])
        while q:
            u = q.popleft()
            if u in visited:
                continue
            visited.add(u)
            for v in self.children.get(u, ()):
                if v == target:
                    return True
                if v not in visited:
                    q.append(v)
        return False

    def direct_referrals(self, user: str) -> Set[str]:
        """Return immediate children (direct referrals)."""
        return set(self.children.get(user, set()))

    def total_reach(self, user: str) -> Set[str]:
        """Return full downstream reach (all direct and indirect referrals)."""
        reached = set()
        q = deque(self.direct_referrals(user))
        while q:
            u = q.popleft()
            if u in reached:
                continue
            reached.add(u)
            for v in self.children.get(u, ()):
                if v not in reached:
                    q.append(v)
        return reached

    def total_reach_count(self, user: str) -> int:
        return len(self.total_reach(user))

    def top_k_by_reach(self, k: int) -> List[Tuple[str,int]]:
        """
        Return list of (user, total_reach_count) sorted descending by reach.
        Caller should pick k based on resource: top 1-10 for quick insights, higher
        k if you want broader leaderboards. Complexity: O(V*(V+E)) due to BFS per node.
        """
        scores = []
        for u in self.nodes:
            scores.append((u, self.total_reach_count(u)))
        scores.sort(key=lambda t: -t[1])
        return scores[:k]

    # ---------------- Part 3 metrics ----------------
    def precompute_reach_sets(self) -> Dict[str, Set[str]]:
        return {u: self.total_reach(u) for u in self.nodes}

    def unique_reach_greedy(self, k: int) -> List[Tuple[str, Set[str]]]:
        """
        Greedy selection to maximize unique coverage.
        Returns list of (user, their_reach_set) selecting up to k users.
        """
        reach_sets = self.precompute_reach_sets()
        selected = []
        covered = set()
        for _ in range(k):
            best = None
            best_new_count = -1
            for u, rset in reach_sets.items():
                if any(u == s for s,_ in selected):
                    continue
                new = rset - covered
                if len(new) > best_new_count:
                    best_new_count = len(new)
                    best = u
            if best is None or best_new_count == 0:
                break
            selected.append((best, reach_sets[best]))
            covered |= reach_sets[best]
        return selected

    def flow_centrality_ranking(self) -> List[Tuple[str, int]]:
        """
        Compute flow centrality score for each node:
        For every ordered pair (s, t) with s != t, and for each v != s,t,
        if dist(s,v) + dist(v,t) == dist(s,t), increment v's score.
        Correct but not heavily optimized. Returns descending ranking list of (node, score).
        """
        nodes = list(self.nodes)
        n = len(nodes)
        # compute BFS distances from each node
        dist: Dict[str, Dict[str, int]] = {}
        for s in nodes:
            dist[s] = self._bfs_distances(s)

        scores = {u: 0 for u in nodes}
        for s in nodes:
            for t in nodes:
                if s == t:
                    continue
                d_st = dist[s].get(t, None)
                if d_st is None:
                    continue
                for v in nodes:
                    if v == s or v == t:
                        continue
                    d_sv = dist[s].get(v, None)
                    d_vt = dist[v].get(t, None)
                    if d_sv is None or d_vt is None:
                        continue
                    if d_sv + d_vt == d_st:
                        scores[v] += 1
        ranking = sorted(scores.items(), key=lambda x: -x[1])
        return ranking

    def _bfs_distances(self, start: str) -> Dict[str,int]:
        d = {}
        q = deque()
        q.append((start, 0))
        while q:
            u, dist_u = q.popleft()
            if u in d:
                continue
            d[u] = dist_u
            for v in self.children.get(u, ()):
                if v not in d:
                    q.append((v, dist_u + 1))
        return d
