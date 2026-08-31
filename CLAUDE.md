# chess_tournament

Local CLI that runs a round-robin chess tournament: schedules rounds,
collects results typed into `.csv` files, computes standings, and renders
`.txt` announcement pages. See `README.md` for the human-facing usage guide
(setup, commands, result codes, graphics styles). This file is operating
guidance for Claude Code sessions.

## Repo-specific rules (override global/company defaults)

- **Do not use any global skills for this repo** (e.g. `git-commit-with-jira`,
  `atlassian`, `sage`, etc.) — they don't apply here.
- **Commit only via plain `git add`/`git commit` through Bash.** Never use a
  commit skill.
- **Only commit when the user explicitly says "commit this."** Never commit
  proactively, even right after finishing a feature.
- Prefer one commit per logical feature/change, matching the existing
  history's style (short imperative subject line, e.g. `git log --oneline`).
- `data/` is git-ignored (see `.gitignore`) — all tournament data
  (`tournament.yaml`, `*.csv`, `*.txt`) is local-only scratch/test content,
  never tracked. Only the Python application code is version-controlled.
- There is no automated test suite. Verify changes by running the CLI
  against a scratch tournament directory under `data/` (e.g.
  `data/test_tournament_1`, which has a full 5-round history already played
  out) and inspecting the printed/written output. Always check backward
  compatibility against tournaments that predate a new optional field.

## Architecture

```
ChessTournament.py   CLI entry point: argparse, "init" and "round" commands
pairings.py          Round-robin seat rotation (generate_pairings, total_rounds)
standings.py         Tallies wins/draws/losses from played rounds -> Standing
ranking.py           Legacy standalone prototype (pre-init/round), kept for reference only
model/
  tournament_meta.py TournamentMeta dataclass, tournament.yaml loading/validation
  player.py          Player dataclass (name, optional note)
  pairing.py         Pairing dataclass + result codes (WHITE_WINS="1", BLACK_WINS="2", DRAW="0")
  standing.py        Standing dataclass (name, wins, draws, losses, points)
  csv_model.py       Generic dataclasses-based CSV reader/writer used by all models above
render/
  page.py            render_page(): shared banner + table layout for every .txt page
  style.py           GraphicsStyle / LineWeight: the box-drawing style system
  table.py           Low-level table primitives (hline, row, boxed, width padding)
  templates.py       The four page builders (starting list, pairings, round/final standings)
```

Data flow for one round: `ChessTournament.py` calls `pairings.py` to
schedule, writes `round_N_pairings.csv` (results blank), the organizer edits
that CSV by hand, then `standings.py` reads all played rounds' CSVs to
compute the running `Standing` per player, and `render/templates.py` turns
all of it into `.txt` pages via `render/page.py`.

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
"round robin", always displays `Round-robin`) and `graphics` (uppercased,
validated against `GRAPHICS_STYLES` — must be kept in sync with
`render/style.STYLES`). Any `ValueError` raised here is caught in
`ChessTournament.main()` and surfaced as `Error: ...`.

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

### Rendering (`render/templates.py`, `render/page.py`, `render/table.py`)

- Chess results render in notation (`1-0`/`0-1`/`½-½`) only in `.txt`; the
  `.csv` always keeps the raw `1`/`2`/`0` codes (`model/pairing.py`).
- Medals (🥇🥈🥉) are exclusive to `FINAL STANDINGS`; round-by-round
  standings use plain ordinals (`show_medals` flag in
  `_render_ranking_page`).
- The tournament's `name:` (if set) renders as a centered line above the
  page title, inside the same banner block; it's a no-op when unset, so
  tournaments without a `name` render identically to before it existed.
- `display_width()`/`char_width()` in `render/table.py` account for
  double-width emoji when padding columns — needed for the medal column.

## Style conventions

- Follow the existing commit message style: short, imperative,
  present-tense subject (see `git log --oneline`).
- No test suite and no linter config exists; match existing code style
  (plain dataclasses, no docstrings, comments only for non-obvious "why").
