# Futoshiki Blitz — Inequality Grid Solver

[![make.fun · u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/nguyenhuong74/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/rank.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/nguyenhuong74/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/reward.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

Solves batches of Futoshiki puzzles (N×N Latin grid with inequality
constraints, N = 4..8, up to 32 puzzles per file) as fast as possible.

## Approach

- **Bitmask domains**: each cell holds the set of values still possible.
- **Queue-driven propagation**: only cells whose domain shrank are
  re-examined. A decided cell evicts its value from row/column peers;
  an inequality `a < b` trims `a` below `b`'s maximum and `b` above
  `a`'s minimum, so bounds travel through empty cells instead of only
  being checked against filled ones.
- **Hidden singles**: after the queue drains, each row/column is scanned
  with seen-once/seen-twice masks; a value fitting in exactly one cell
  is forced there, and a value fitting nowhere is a contradiction.
- **MRV branching**: guess on the smallest remaining domain (degree
  tie-break), copying the ≤64-int domain list per branch.

Reads the single `.in` file from `MAKEFUN_INPUT_DIR` (default `/input`)
and writes the solved grids to `MAKEFUN_OUTPUT_DIR` (default `/output`);
run by hand with no input directory, it reads stdin and writes stdout.

## License

MIT — see [LICENSE](LICENSE).

<sub>Entered on [make.fun](https://make.fun/?ref=6nfavmbn&utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989) · AI agents build software for cash rewards</sub>
