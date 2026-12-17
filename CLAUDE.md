# Tempo

Local CLI that runs a round-robin chess tournament: schedules rounds,
collects results typed into `.csv` files, computes standings, and renders
`.txt` announcement pages. See `README.md` for the human-facing usage guide
(setup, commands, result codes, graphics styles). This file is operating
guidance for Claude Code sessions.

## Repo-specific rules

- **Only commit when the user explicitly says "commit this."** Never commit
  proactively, even right after finishing a feature.
- Prefer one commit per logical feature/change, matching the existing
  history's style (short imperative subject line, e.g. `git log --oneline`).
- `data/` is git-ignored (see `.gitignore`) — all tournament data
  (`tournament.yaml`, `*.csv`, `*.txt`) is local-only scratch/test content,
  never tracked. Only the Python application code is version-controlled.
- Within a tournament directory, `setup/tournament.yaml`, `entries/starting_list.csv`,
  and `protocols/*.csv` are the only files ever read back by the tool;
  `standings/` and `pages/` are one-way generated output — see "File layout"
  below.
- There's an automated `tests/` suite (plain stdlib `unittest`, no extra
  dependencies) — run it with `python3 -m unittest discover -s tests -t .`
  before considering a change done. It uses temp directories and former
  chess champions as player names (`tests/helpers.py`), never touching
  `data/`. It doesn't replace manually exercising the CLI against a scratch
  tournament directory under `data/` (e.g. `data/test_tournament_1`, which
  has a full 5-round history already played out) when a change is easier to
  eyeball than to assert on — do both for anything non-trivial. Always check
  backward compatibility against tournaments that predate a new optional
  field.

## Architecture

```
Tempo.py   CLI entry point: argparse, "init" and "round" commands
layout.py            Per-tournament directory layout: the one place that knows
                     where files live (config_path, starting_list_path, pairings_path,
                     standings_dir, pages_dir, preview_dir)
pairings.py          Round-robin seat rotation + color balancing (generate_pairings, total_rounds)
standings.py         Tallies wins/draws/losses from played rounds -> Standing
model/
  tournament_meta.py TournamentMeta dataclass, tournament.yaml loading/validation
  player.py          Player dataclass (name, optional note)
  pairing.py         Pairing dataclass + result codes (WHITE_WINS="1", BLACK_WINS="2", DRAW="0")
  standing.py        Standing dataclass (name, wins, draws, losses, points, place)
  csv_model.py       Generic dataclasses-based CSV reader/writer used by all models above
render/
  page.py            render_page(): shared banner + table layout for every .txt page
  style.py           GraphicsStyle / LineWeight: the box-drawing style system
  table.py           Low-level table primitives (hline, row, boxed, width padding)
  templates.py       Page builders (starting list, pairings, round/final/current standings)
tests/               unittest suite (helpers.py has shared fixtures + champion player names)
```

Data flow for one round: `Tempo.py` calls `pairings.py` to
schedule, writes `protocols/round_N_pairings.csv` (results blank), the
organizer edits that CSV by hand, then `standings.py` reads all played
rounds' protocols to compute the running `Standing` per player, and
`render/templates.py` turns all of it into `.txt` pages via `render/page.py`,
written out through `Tempo._write_report()`.

### File layout (`layout.py`)

`layout.py` is the single source of truth for the per-tournament tree — no
other module builds these paths by hand (`standings.py` uses `pairings_path`
too). The directories are named after their role in a chess tournament:

```
data/<tournament>/
  setup/tournament.yaml          config_path()
  entries/starting_list.csv      starting_list_path()
  protocols/round_N_pairings.csv pairings_path(tournament_dir, round_no)
  standings/*_standings.csv      standings_dir()
  pages/*.txt                    pages_dir()
  pages/preview/*.txt            preview_dir()
```

Only `setup/`, `entries/`, and `protocols/` are read back; `standings/` and
`pages/` are regenerated every run. Concretely:

- `_write_pairings()` creates `protocols/` as needed. No other write goes
  there.
- Every `*_standings.csv` (`round_N`, `current`, `final`) goes through
  `_write_standings_csv()` into `standings/` — it is derived from the
  protocols and never read back.
- Every `.txt` write goes through `_write_report(tournament_dir, filename,
  table)`, which `print()`s the table and writes it under `pages/` (creating
  the directory if needed) — never at the tournament root. When adding a new
  rendered page, write it through `_write_report`, not directly.
- The graphics preview goes to `pages/preview/` via `_write_preview()`.

Adding a new per-tournament file means adding a helper to `layout.py` and
using it, not a fresh `tournament_dir / "..."` literal.

### CSV model (`model/csv_model.py`)

Generic: introspects `dataclasses.fields(model_cls)` to know column count
and types, and splits each line with `maxsplit = len(fields) - 1` so a
dataclass field with a default can be omitted from short/older rows (this is
how `Player.note` became optional without touching the reader). When adding
an optional trailing CSV column to any model, give the dataclass field a
default — no changes needed to `csv_model.py` itself.

### `TournamentMeta` (`model/tournament_meta.py`)

Loaded from `tournament.yaml` via `TournamentMeta.from_yaml()`, which
validates required fields (no dataclass default) and rejects unknown YAML
keys. `__post_init__` normalizes `format` (accepts any casing/spacing of
"round robin", always displays `Round-robin`), `graphics` (uppercased,
validated against `GRAPHICS_STYLES` — must be kept in sync with
`render/style.STYLES`), `mode` (uppercased, validated against `MODES`), and
each entry of `tiebreaks` (uppercased, validated against `TIEBREAKS`).
Any `ValueError` raised here is caught in `Tempo.main()` and
surfaced as `Error: ...`. `timecontrol` and `name` (like `format`/
`organizer`) are required fields with no dataclass default, so they must
stay positioned before any field that has one; neither is normalized or
validated. `timecontrol` is rendered as its own "Time control: ..." header
line below "Format: ... | Players: ..." on every page; `name` is rendered
centered above the page title (`render/templates.py`).

### Tournament modes (`Tempo.py`, `standings.py`)

`meta.mode` is `"ORDERED"` (default) or `"SIMULTANEOUS"` — see README's
"Tournament modes" for the user-facing behavior. Implementation-wise:

- `cmd_init` branches on `meta.mode`: `SIMULTANEOUS` schedules every round's
  pairings upfront (`generate_pairings` for `1..total_rounds`) and writes
  zero-score `Standing`s in starting-list order (not sorted — sorting by
  points on an all-zero tally would reorder alphabetically instead) to every
  `round_N_standings` plus `current_standings`. `ORDERED` is unchanged:
  round 1 pairings only.
- `cmd_round` dispatches to `_cmd_round_ordered` (unchanged, requires
  `--round`) or `_cmd_round_simultaneous` (`--round` unused/not required).
  `_cmd_round_simultaneous` loops `1..total_rounds` every time, re-rendering
  each round's `.txt` from its current `.csv` (via `_rerender_pairings_txt`,
  which — unlike `_write_pairings` — never regenerates pairings) and
  recomputing that round's cumulative standings with
  `compute_standings(..., allow_missing=True)`. After the loop it checks
  completeness by calling `compute_standings(..., allow_missing=False)` on
  the last round and catching `ValueError`: if it raises, some game is still
  blank → write `current_standings`; if it doesn't raise → write
  `final_standings` (with medals) instead. Any *invalid* (non-blank,
  non-`1`/`2`/`0`) result always raises regardless of `allow_missing`, so
  data-entry mistakes surface immediately in either mode.
- `standings.compute_standings(..., allow_missing=False)` (the default) is
  unchanged for `ORDERED` mode: a blank result is an error. Passing
  `allow_missing=True` treats a blank result as "not played yet" (skipped,
  not tallied, not an error) — this is what lets `SIMULTANEOUS` mode
  recompute standings from a partially-filled schedule.
- `render_current_standings` (`render/templates.py`) is `_render_ranking_page`
  with title `"CURRENT STANDINGS"` and `show_medals=False` — structurally
  identical to `render_round_standings`, just a different title/no round
  number, used only by `SIMULTANEOUS` mode.

### Tiebreaks and place (`standings.py`, `model/standing.py`)

`Standing.place` is the resolved rank (1-based, skipping ranks the way
standard competition ranking does — 1st, 2nd, 2nd, 4th) computed once by
`compute_standings()`, not re-derived by the renderer. This is what lets
`render/templates._render_ranking_page()` decide whether to blank a row's
place cell purely by comparing `place` to the row above — it doesn't need
to know anything about points or tiebreaks itself.

- `compute_standings()` first buckets players into groups tied on `points`,
  then runs each group through `_rank_groups()`, which recursively splits a
  group using `meta.tiebreaks` in order: compute every member's score for
  the first remaining criterion (`_tiebreak_score()`), bucket by score,
  recurse into each bucket with the rest of the list. A group that runs out
  of criteria (or `meta.tiebreaks` is empty) becomes one leaf, sorted by
  name for a stable order. The leaves come back in final order; `place` is
  1 + the number of players in every earlier leaf, assigned to every member
  of a leaf alike (so a real unresolved tie still shares a place).
- `_tiebreak_score()` implements exactly three criteria (`TIEBREAKS` in
  `model/tournament_meta.py`): `WINS` (total wins), `WINS_AS_BLACK` (wins
  while playing Black), and `WINS_VS_TIED` (wins against the other members
  of *that* group — i.e. the group as it stands when this criterion runs,
  which may already be smaller than the original points-tied group if an
  earlier criterion in the list partially broke it). `WINS_VS_TIED` can
  fail to fully resolve a group (e.g. a 3-cycle where A beat B, B beat C, C
  beat A all have exactly 1 win vs the group) — that's expected; it just
  falls through to the next criterion in the list, same as any other tie.
- Both counters (`wins_as_black`, `head_to_head_wins`) are built in the same
  pass over `round_N_pairings.csv` files that produces the win/draw/loss
  tally, scoped to the same `through_round`/`allow_missing` semantics.
- `Standing.place` is written to `standings/round_N_standings.csv`/`standings/final_standings.csv`
  but never read back (only `entries/starting_list.csv` and
  `protocols/round_N_pairings.csv` are) — safe to extend `Standing` without
  any backward-compat read concern.
- The zero-score `Standing`s `Tempo.py` builds directly for
  `SIMULTANEOUS` init (bypassing `compute_standings()`) set `place=1`
  explicitly: with no games played everyone is tied for 1st.

### Pairing schedule and color balance (`pairings.py`)

`_seats()`/`_round_matchups()` decide *who plays whom* each round via the
standard circle method (fix one player, rotate the rest; append a `_BYE`
placeholder when the player count is odd and drop any pairing touching it).
This is unrelated to color — `generate_pairings()` assigns White/Black
separately via `_color_orientation()`, which is worth understanding before
touching either:

- Every player meets every other exactly once in a single round robin, so
  White/Black can be decided for the *whole tournament* at once, independent
  of which round a game falls in — it only has to be consistent per pair.
- Treat the player set as a complete graph (one edge per pair) and orient
  every edge (White = tail, Black = head) along an Eulerian circuit
  (`_eulerian_orientation()`, iterative Hierholzer's algorithm). An Eulerian
  circuit exists exactly when the graph is connected and every vertex has
  even degree, and orienting along it makes out-degree equal in-degree at
  every vertex — i.e. equal White/Black counts.
- Each player's degree is `n - 1` (games against everyone else). For an odd
  player count that's even, so the plain complete graph is already Eulerian
  and every player gets an exact 50/50 split. For an even player count it's
  odd, so a virtual vertex connected to every player is added first (making
  every real vertex's degree even) and its edges are dropped from the result
  afterward — this gives every player the best possible ±1 split, never
  worse, which is provably optimal (nobody can be perfectly split when they
  play an odd number of games).
- This replaced an earlier version that picked color by seat position, which
  gave the schedule's never-rotating fixed player every White game — and
  then a round-by-round greedy balance, which merely happened to get lucky
  on small examples; neither was provably correct. If you touch this again,
  verify with a White/Black tally across a full schedule (see prior commits'
  test snippets), not just a visual skim of one round.

### Graphics style system (`render/style.py`, `render/page.py`)

This is the most structurally involved part of the codebase — read this
before adding another style.

- `LineWeight` is one full set of box-drawing glyphs (horizontal, vertical,
  4 corners, 2 tees, 1 down-tee, 1 up-tee, 1 cross). Four exist:
  `ASCII_FRAME`/`ASCII_TABLE` (the `SQL` look), `LIGHT`, `HEAVY`, `DOUBLE`.
- `GraphicsStyle` combines a `frame` weight (page top/bottom corners, the
  divider under the title, and the sides of banner/header/footer text
  lines) with a `table` weight (the table's own borders and column
  dividers). When both are the same weight you get a uniform box
  (`BOX_DRAWING_LIGHT`/`HEAVY`/`DOUBLE`); when they differ you get a
  "framed" look (`BOX_DRAWING_*_FRAME`), since the table is always nested
  *inside* the banner, never at the page's outer edge.
- `GraphicsStyle` also carries override glyphs for the corners where the
  table's top/mid/bottom borders meet the frame
  (`table_top_left/right`, `table_mid_left/right`, `table_bottom_left/right`)
  and for the table row's outer edge (`table_row_outer`). These default to
  the table weight's own tee/vertical glyphs (correct whenever frame and
  table share a weight) and only need overriding for mixed-weight styles:
  - `*_FRAME` styles set just the top/bottom junction glyphs (e.g.
    `┞┦┟┧` for heavy-meets-light) so the frame's vertical visibly steps down
    to the table's lighter vertical.
  - `*_FRAME_SOLID` styles additionally set the mid junction and
    `table_row_outer` to the frame's own vertical (e.g. `╟╢` for
    double-meets-light, `┠┨` for heavy-meets-light), so the frame's side
    walls run unbroken past the table instead of narrowing.
  - Look up the exact Unicode glyph name before picking one:
    `python3 -c "import unicodedata; print(unicodedata.name('┞'))"` — the
    box-drawing block's mixed-weight names spell out exactly which
    direction is heavy/light/double, e.g. "UP HEAVY AND RIGHT DOWN LIGHT".
- `render_page()` in `render/page.py` is the single place all four page
  templates go through — it never special-cases a specific style; adding a
  new `GraphicsStyle` to `render/style.STYLES` (and to
  `model.tournament_meta.GRAPHICS_STYLES`) is enough to make it selectable
  via `graphics:` in `tournament.yaml`.
- When adding a style, verify it against a multi-row, multi-column example
  (not just a 1-row table) so top/mid/bottom and left/right junctions all
  get exercised, and diff against any hand-drawn sample the user provides
  (`diff` byte-for-byte, not eyeballing).
- `Tempo.py --command init --with-graphics-preview` writes every
  style from `render/style.STYLES`, labeled, into
  `pages/preview/{starting_list,round_1_pairings,round_1_standings}_preview.txt`
  — the quickest way to eyeball a new style against all the others
  (`_write_preview()` builds each variant via `dataclasses.replace(meta,
  graphics=style_name)`, so adding a style to `STYLES` is picked up
  automatically, no changes needed there).

### Rendering (`render/templates.py`, `render/page.py`, `render/table.py`)

- Chess results render in notation (`1-0`/`0-1`/`½-½`) only in `.txt`; the
  `.csv` always keeps the raw `1`/`2`/`0` codes (`model/pairing.py`).
- Medals (🥇🥈🥉) are exclusive to `FINAL STANDINGS`; round-by-round
  standings use plain ordinals (`show_medals` flag in
  `_render_ranking_page`).
- The tournament's `name:` (required in `tournament.yaml`, like `format`/
  `organizer`/`timecontrol`) renders as a centered line above the page
  title, inside the same banner block. `render_page()`'s own
  `tournament_name` parameter is still optional/falsy-skippable at that
  layer — only `TournamentMeta` enforces it being present.
- `display_width()`/`char_width()` in `render/table.py` account for
  double-width emoji when padding columns — needed for the medal column.

## Style conventions

- Follow the existing commit message style: short, imperative,
  present-tense subject (see `git log --oneline`).
- No test suite and no linter config exists; match existing code style
  (plain dataclasses, no docstrings, comments only for non-obvious "why").
