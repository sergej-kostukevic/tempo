# Tempo — Chess Tournament Manager

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

A small local CLI for running a round-robin chess tournament: it schedules
rounds, collects results, computes standings, and renders everything as
plain-text `.txt` pages you can print or paste, alongside machine-readable
`.csv` files.

Everything is local — no server, no database, no accounts. Each tournament
lives in its own folder under `data/`, laid out as:

```
data/<tournament>/
  setup/tournament.yaml           # config (see below)
  entries/starting_list.csv       # input: the player list
  protocols/round_N_pairings.csv  # working data: pairings + results you fill in
  standings/*_standings.csv       # derived data: standings, written by the tool
  pages/*.txt                     # rendered output — never read back by the tool
```

Only `setup/tournament.yaml`, `entries/starting_list.csv`, and the
`protocols/*.csv` files are ever read back by the tool; everything under
`standings/` and `pages/` is one-way generated output.

## Requirements

- Python 3
- `PyYAML` (see `requirements.txt`)

```bash
pip install -r requirements.txt
```

## Setting up a tournament

Create a folder under `data/<tournament_name>/` with two files:
`setup/tournament.yaml` and `entries/starting_list.csv`.

**`setup/tournament.yaml`**

```yaml
name: Prague Masters, 9th edition   # required, shown at the top of every page
format: Round Robin                 # required (case/spacing-insensitive, see below)
organizer: Prague Chess Club        # required
timecontrol: 90 min + 30s/move      # required, shown as-is on every page
graphics: BOX_DRAWING_LIGHT         # optional, defaults to SQL — see "Graphics styles"
mode: ORDERED                       # optional, defaults to ORDERED — see "Tournament modes"
tiebreaks:                          # optional, defaults to none — see "Tiebreaks"
  - WINS_VS_TIED
  - WINS
  - WINS_AS_BLACK
win_points: 1                       # optional, defaults to 1
draw_points: 0.5                    # optional, defaults to 0.5
loss_points: 0                      # optional, defaults to 0
```

`name`, `format`, `organizer`, and `timecontrol` are all required. `format`
accepts any spelling/casing of "round robin" (`Round Robin`, `round-robin`,
`round_robin`, ...) and is always displayed as `Round-robin`. `timecontrol`
is shown as "Time control: ..." on its own line right below
"Format: ... | Players: ..." on every rendered page.

**`entries/starting_list.csv`** — one player per line, name first. A second column
is optional and shown as a "Note" in `starting_list.txt` (handy for an email
address, club, or rating):

```
Emanuel Lasker, emanuel.lasker@lichess.org
Jose Raul Capablanca
```

## Running a tournament

```bash
python3 Tempo.py --tournament <name> --command init
python3 Tempo.py --tournament <name> --command round [--round <N>]
```

What `init` and `round` do depends on the tournament's `mode` — see
"Tournament modes" below. In both modes, the number of rounds is derived
automatically from the player count (a single round-robin: everyone plays
everyone once, with a bye round added for odd player counts).

### Recording results

Open the round's file under `protocols/` (`round_N_pairings.csv`) and fill in
the third column for each game:

| Code | Meaning    |
|------|------------|
| `1`  | White wins |
| `2`  | Black wins |
| `0`  | Draw       |

```
Emanuel Lasker, Jose Raul Capablanca, 1
Wilhelm Steinitz, Alexander Alekhine, 0
```

The rendered `.txt` shows results in chess notation (`1-0`, `0-1`, `½-½`);
the `.csv` always keeps the raw `1`/`2`/`0` codes. An invalid (non-blank,
non-`1`/`2`/`0`) code always raises an error naming the game; a *missing*
code is an error in `ORDERED` mode but is simply "not played yet" in
`SIMULTANEOUS` mode.

## Tournament modes

Set `mode:` in `tournament.yaml` (case-insensitive) to control how `init`
and `round` behave.

### `ORDERED` (default)

Rounds are played and recorded one at a time, in order.

```bash
# Generate the starting list and round 1 pairings
python3 Tempo.py --tournament <name> --command init

# After round N's games are played, fill in results in the round's protocol,
# protocols/round_N_pairings.csv, then advance:
python3 Tempo.py --tournament <name> --command round --round <N>
```

`init` writes:
- `pages/starting_list.txt` — the player list, rendered from your
  `entries/starting_list.csv`
- `protocols/round_1_pairings.csv` + `pages/round_1_pairings.txt` — round 1's
  pairings, results blank

`round --round N` requires every game in `protocols/round_N_pairings.csv` to
already have a result, then writes:
- `pages/round_N_pairings.txt` — re-rendered with the results filled in
- `standings/round_N_standings.csv` + `pages/round_N_standings.txt` — standings
  after round N
- if round N was the last round: `standings/final_standings.csv` +
  `pages/final_standings.txt` (with medals)
- otherwise: `protocols/round_{N+1}_pairings.csv` +
  `pages/round_{N+1}_pairings.txt` for the next round

### `SIMULTANEOUS`

Every round's pairings are scheduled upfront, and players report results
whenever they play — in any round, in any order, at their own pace (handy
when a group meets casually rather than playing strict, round-by-round
sessions).

```bash
# Generate the starting list and every round's pairings at once
python3 Tempo.py --tournament <name> --command init

# Whenever any games have been played, fill in their results in the matching
# protocols/round_N_pairings.csv (any round, any number of games), then:
python3 Tempo.py --tournament <name> --command round
```

`init` writes:
- `pages/starting_list.txt` — the player list, rendered from your
  `entries/starting_list.csv`
- `protocols/round_N_pairings.csv` for **every** round — results blank
- `standings/round_N_standings.csv` + `pages/round_N_standings.txt` for every
  round — all players listed in starting-list order with a 0-0-0 record (no
  medals)
- `standings/current_standings.csv` + `pages/current_standings.txt` — same as
  above; this is the running "how things stand right now" page until the
  tournament is complete

`round` (no `--round` needed) re-renders every round's page from whatever
results are currently in its protocol, recomputing every round's standings
from scratch, then either:
- if every game in every round now has a result: writes
  `standings/final_standings.csv` + `pages/final_standings.txt` (with medals), or
- otherwise: updates `standings/current_standings.csv` +
  `pages/current_standings.txt` with the standings so far (no medals).

## Tiebreaks

Players level on points share the same place by default (e.g. two players
tied for 2nd both show "2nd", and the next distinct place is "4th"). Set
`tiebreaks:` in `tournament.yaml` to a list of criteria to try, in order,
before falling back to a shared place:

| Value | Meaning |
|-------|---------|
| `WINS_VS_TIED` | Ranks players by wins against the others they're tied with. With more than 2 tied, it's the count of wins against every other player still in that tied group. |
| `WINS` | Ranks players by total wins. |
| `WINS_AS_BLACK` | Ranks players by total wins playing Black. |

Each criterion only has to separate players still tied after the ones
before it; players still tied after every criterion in the list share a
place, same as with no `tiebreaks` at all.

## Graphics styles

Set `graphics:` in `tournament.yaml` to change how every `.txt` page is
drawn. Values are case-insensitive.

| Value | Look |
|-------|------|
| `SQL` (default) | Classic ASCII table: `+---+`, `\|`, `=` |
| `BOX_DRAWING_LIGHT` | Thin Unicode box-drawing throughout |
| `BOX_DRAWING_HEAVY` | Thick Unicode box-drawing throughout |
| `BOX_DRAWING_DOUBLE` | Double-line Unicode box-drawing throughout |
| `BOX_DRAWING_DOUBLE_FRAME` | Double-line outer frame, light table inside |
| `BOX_DRAWING_DOUBLE_FRAME_SOLID` | Same, but the double side walls run unbroken past the table |
| `BOX_DRAWING_HEAVY_FRAME` | Heavy outer frame, light table inside |
| `BOX_DRAWING_HEAVY_FRAME_SOLID` | Same, but the heavy side walls run unbroken past the table |

Not sure which to pick? Add `--with-graphics-preview` to `init`:

```bash
python3 Tempo.py --tournament <name> --command init --with-graphics-preview
```

This writes every style, one after another (each labeled with its name),
into `pages/preview/starting_list_preview.txt`, `round_1_pairings_preview.txt`,
and `round_1_standings_preview.txt` (the standings preview always shows an
all-zero, starting-list-ordered table, regardless of `mode`) — so you can
compare them all at once and pick one for `graphics:`. Ignored by the `round`
command.

## Project layout

```
Tempo.py                 CLI entry point (init / round commands)
layout.py                Per-tournament directory layout (setup/, entries/, protocols/, standings/, pages/)
pairings.py              Round-robin scheduling
standings.py             Score tallying from played rounds
model/                   Dataclasses + generic CSV (de)serialization, tournament.yaml loading
render/                  .txt page rendering (layout, box-drawing styles, page templates)
data/<tournament>/       Per-tournament input + generated output (not version-controlled)
```

Inside a tournament, `setup/` and `entries/` hold what you author, `protocols/`
holds each round's schedule and results, and `standings/` + `pages/` hold the
generated output.

## Running the tests

```bash
python3 -m unittest discover -s tests -t .
```

The suite is plain stdlib `unittest` — no extra dependencies. It covers the
CSV model, `tournament.yaml` validation, pairing/color-balance math,
standings tiebreaks, every rendering layer (including golden-output checks
for `render_page`), and end-to-end `init`/`round` flows for both tournament
modes. Test scenarios use former world chess champions as stand-in player
names (see `tests/helpers.py`).

## Notes

- `data/` is git-ignored — tournament files are local-only, never committed.
- Only application code and `tests/` are under version control; tournament
  data itself is still best verified by running the CLI against a scratch
  tournament directory under `data/`.
