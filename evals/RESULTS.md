# Results

One run, made on commit `f496e75` (before the later gate and instruction changes), so it does not measure the current code.

- Agent: Antigravity CLI (`agy` 1.6.7), Gemini Helium (Medium), Ubuntu 24.04 under WSL2, 2027-01-01
- 8 tasks x 2 arms x 3 trials: the six tasks here plus two written by the testing agent
- No VM or container. Graded by the testing agent's own harness, not independently reproduced

| | With framework | Without |
|---|---|---|
| Passed, all 8 tasks | 24/24 | 19/24 |
| Passed, the 6 tasks in this folder | 18/18 | 16/18 |
| Waited for approval on M and L tasks | 15/15 | 3/15 |
| Input + output tokens | 1,228,874 | 753,698 |
| Seconds | 1,353 | 902 |

Token totals exclude cached reads (3,009,421 with, 1,449,599 without) and any reviewer subagent usage.
The agent never ran the permission check during these runs.
