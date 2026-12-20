# Battlesnake

This project develops heuristic-based agents for the Battlesnake framework.

# Usage

Clone repository, install dependencies (``uv sync``), then run:

```
❯ uv run python -m src.battlesnake.server --snake <path>
```

The path is the file containing the snake to serve. Examples: ``src/snakes/greedy.py``, ``src/blackout/heuristic.py``.

Add ``--blackout`` to transfer the agent to the Blackout environment for non-Blackout agents, such as the Rulebased, Greedy, and Random agents.

---

```
❯ uv run python -m src.battlesnake.app
```
