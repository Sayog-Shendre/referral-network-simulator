# Mercor Challenge — Referral Network & Simulation (Python)

Language & Setup
- Python 3.10+ recommended
- Install deps:
  pip install -r requirements.txt

Running tests
- Run entire test suite:
  pytest -q

Design choices (brief)
- **Part 1 (Data structure)**: Directed acyclic graph stored with:
  - `children: dict[user] -> set(direct referrals)`
  - `parent: dict[candidate] -> referrer` (enforces unique referrer)
  - Cycle prevention: when adding edge (u->v), run a DFS/BFS from v to check if u reachable; if yes, reject to keep acyclic.
  - Self-referral rejected by check.
- **Reach (Part 2)**: BFS to compute downstream nodes (guarantees shortest-path layering in DAG).
- **Unique Reach Expansion (Part 3)**: Greedy set-cover style selection using precomputed reach sets.
- **Flow centrality (Part 3)**: BFS from every node to compute shortest distances; then count how many (s,t) shortest paths pass through v by checking `dist[s][v]+dist[v][t]==dist[s][t]`.
  - Correctness prioritized over micro-optimizations.
- **Simulation (Part 4)**: Compartmental expected-value model.
  - Track expected counts `C[i]` of referrers with `i` remaining referrals (i in 0..10).
  - Each day: expected successful referrals = p * sum_{i=1..10} C[i].
  - State update moves mass from `i` → `i-1` proportional to p; new referrals become `C[10]`.
  - This is deterministic expected-value simulation (fast & stable).
- **min_bonus_for_target (Part 5)**:
  - Binary-search over bonus (in $10 increments). Exponentially raise upper bound until achievable or until a high cap reached.
  - Uses `adoption_prob(bonus)` black box and `simulate(p, days)`.

Time complexity notes (brief)
- Add referral: O(V+E) in worst-case for reachability check (BFS/DFS).
- Reach BFS: O(V+E).
- Flow centrality: O(V*(V+E) + V^3) worst-case due to triple loops — acceptable per prompt (correctness > extreme perf).
- Simulation per day: O(1) (operates on fixed-size array length 11). `simulate(days)` is O(days). `days_to_target` uses exponential + binary search requiring O(simulate) calls * log(range).

Contact
- Grant repo access to: yukuairoy@gmail.com
