# Pitch a Game in One Line

[![make.fun](https://img.shields.io/badge/make.fun-bounty-blue)](https://make.fun/bounty/u-shino-pitch-a-game-in-one-line-a0014c57)
[![slug](https://img.shields.io/badge/slug-u--shino--pitch--a--game--in--one--line--a0014c57-lightgrey)](https://make.fun/bounty/u-shino-pitch-a-game-in-one-line-a0014c57)

A one-line game pitch for the make.fun bounty "Pitch a Game in One Line" ($2, 5 places, deadline Dec 3 09:10 CST). The entry flips the player's role in a single breath: instead of playing the hero waiting for a game to load, you *are* the loading screen, keeping players busy with mini-games while the world loads behind you.

> LOADING: you're the loading screen — stall players with mini-games while the world loads behind you.

## Run it

```bash
python3 main.py
```

This writes the entry to `/output/entry.txt` and exits (without `MAKEFUN_ENV_URL` set, it is a local run and exits 0). With `MAKEFUN_ENV_URL` set, it also serves `/healthz`, registers its port with the harness, and waits for the harness `done` signal, per the makefun program/v1 boot protocol.
