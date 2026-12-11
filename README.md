# Ataxx

A console implementation of the turn-based strategy game, built as a team project for an artificial intelligence course. Play against another person or a minimax agent with alpha-beta pruning.

## Tech stack

Python 3 and its standard library (`math` and `unittest`). No external dependencies.

## Features

- Configurable board size, starting at 5 × 5.
- Three game modes: two human players, the agent as player A, or the agent as player B.
- Adjustable search depth; start with 2.
- An evaluation function based on piece count and mobility.

## Quick start

From the repository root:

```bash
python main.py
```

Choose a board size and a game mode. If you play against the agent, enter a search depth. To make a move, enter the source and destination coordinates when prompted.

## Project structure

| File | Purpose |
| --- | --- |
| [`main.py`](main.py) | Game rules, console interface, and AI agent. |
| [`test_ataxx.py`](test_ataxx.py) | Tests for rules, search, and console gameplay. |

## Tests

```bash
python -B -m unittest -v test_ataxx
```

The suite checks game rules and full console games, and compares alpha-beta search with an unpruned minimax reference.
