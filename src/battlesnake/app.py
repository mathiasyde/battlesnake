from blackout.heuristic import BlackoutHeuristicSnake
import copy
import pickle
from dataclasses import replace

from rich.text import Text
from textual.app import App, ComposeResult, RenderResult
from textual.containers import Container, Grid, Horizontal
from textual.widget import Widget
from textual.widgets import Footer, Header

from battlesnake.arena import Arena
from battlesnake.constants import BLACKOUT_VISIBILITY, SIZE
from battlesnake.health import Eliminated
from battlesnake.position import Position
from blackout.arena import BlackoutArena
from blackout.snake import BlackoutSnake
from snakes.greedy import GreedySnake
from snakes.heuristic import HeuristicSnake
from snakes.random import RandomSnake
from snakes.rulebased import RulebasedSnake

COLORS = ("red", "green", "yellow", "purple")


def snake_colors(arena: Arena) -> dict[str, str]:
    return {
        snake_id: COLORS[index % len(COLORS)]
        for index, snake_id in enumerate(arena.bodies)
    }


def render_board(
    snake_positions: dict[Position, tuple[str, bool]],
    foods: list[Position],
    colors: dict[str, str],
    visible_positions: set[Position] | None = None,
) -> Text:
    result = Text()
    food_positions = set(foods)

    for y in range(SIZE - 1, -1, -1):
        for x in range(SIZE):
            position = Position(x, y)
            snake = snake_positions.get(position)

            if snake is not None:
                snake_id, is_alive = snake
                style = colors[snake_id]
                if not is_alive:
                    style = f"{style} dim"
                result.append("██", style=style)
            elif position in food_positions:
                result.append("██", style="white")
            elif visible_positions is not None and position not in visible_positions:
                result.append("··", style="dim")
            else:
                result.append("░░", style="dim white")

        result.append("\n")

    return result


class ArenaWidget(Widget):
    def __init__(self, fetch):
        super().__init__(id="global-arena")
        self.fetch = fetch
        self.border_title = "Global arena"

    def render(self) -> RenderResult:
        arena = self.fetch()
        alive_count = sum(arena.is_alive(snake_id) for snake_id in arena.bodies)
        snake_positions = {
            segment: (snake_id, arena.is_alive(snake_id))
            for snake_id, body in arena.bodies.items()
            for segment in body
        }

        result = Text()
        result.append(f"Turn {arena.turn} · {alive_count}/{len(arena.bodies)} alive\n")
        result.append(f"Food {len(arena.foods)}\n", style="dim")
        result.append_text(
            render_board(snake_positions, arena.foods, snake_colors(arena))
        )
        return result


class SnakeViewWidget(Widget):
    def __init__(self, fetch, snake_id: str):
        super().__init__()
        self.fetch = fetch
        self.snake_id = snake_id
        self.border_title = f"Snake {snake_id} memory"

    def render(self) -> RenderResult:
        arena = self.fetch()
        live_view = arena.make_view(self.snake_id)
        snake = arena.snakes[self.snake_id]
        remembered_view = (
            snake.last_view
            if isinstance(snake, BlackoutSnake) and snake.last_view is not None
            else None
        )
        view = remembered_view or live_view
        if remembered_view is not None:
            view = replace(view, health=live_view.health)
        colors = snake_colors(arena)
        snake_positions = {
            segment: (opponent_id, arena.is_alive(opponent_id))
            for opponent_id, body in view.opponents.items()
            if opponent_id in colors
            for segment in body
        }
        snake_positions.update(
            {segment: (self.snake_id, view.is_alive) for segment in view.body}
        )

        visible_positions = None
        if isinstance(arena, BlackoutArena):
            visible_positions = {
                Position(x, y)
                for y in range(SIZE)
                for x in range(SIZE)
                if Position.distance(Position(x, y), view.head) <= BLACKOUT_VISIBILITY
            }

        result = Text()
        result.append("██", style=colors[self.snake_id])
        name = type(snake).__name__
        if isinstance(snake, BlackoutSnake):
            name = type(snake.super).__name__ + " (Blackout)"
        result.append(f" {name}\n", style="bold")
        if isinstance(view.health, Eliminated):
            reason = view.health.reason.name.replace("_", " ").lower()
            result.append(f"Eliminated: {reason}\n", style="dim")
        else:
            result.append(f"Health {view.health.amount} · Segments {view.length}\n")

        visible_count = (
            len(visible_positions) if visible_positions is not None else SIZE**2
        )
        source = f"Memory T{view.turn}" if remembered_view is not None else "Live view"
        result.append(f"{source} · {visible_count}/{SIZE**2} seen\n", style="dim")
        result.append_text(
            render_board(snake_positions, view.foods, colors, visible_positions)
        )
        return result


class ArenaApp(App):
    history: list[BlackoutArena]

    CSS = """
        Screen {
            layout: vertical;
        }

        #dashboard {
            width: 100%;
            height: 1fr;
            overflow: auto;
            padding: 1 2;
        }

        #global-row {
            width: 100%;
            height: auto;
            align-horizontal: center;
        }

        #global-arena,
        SnakeViewWidget {
            height: 16;
            border: round $primary;
            padding: 0 1;
        }

        #global-arena {
            width: 30;
            margin: 0 0 1 0;
        }

        #snake-cards {
            width: 100%;
            height: auto;
            grid-size: 2;
            grid-columns: 1fr 1fr;
            grid-gutter: 1 1;
        }

        SnakeViewWidget {
            width: 100%;
            min-width: 28;
        }
    """

    def __init__(self):
        super().__init__()
        self.history = [BlackoutArena()]

        self.arena.add_player(BlackoutHeuristicSnake())
        self.arena.add_player(BlackoutSnake(HeuristicSnake()))
        self.arena.add_player(BlackoutSnake(RulebasedSnake()))
        self.arena.add_player(BlackoutSnake(GreedySnake()))

        self.arena.reset()

    @property
    def arena(self):
        return self.history[-1]

    BINDINGS = [
        ("q", "quit", "Quit app"),
        ("r", "reset", "Reset Arena"),
        ("space", "step", "Step Arena"),
        ("u", "undo", "Undo history"),
        ("d", "dump", "Dump state"),
    ]

    def compose(self) -> ComposeResult:
        yield Header()
        with Container(id="dashboard"):
            with Horizontal(id="global-row"):
                yield ArenaWidget(lambda: self.arena)
            with Grid(id="snake-cards"):
                for snake_id in self.arena.snakes:
                    yield SnakeViewWidget(lambda: self.arena, snake_id)
        yield Footer()

    def refresh_boards(self) -> None:
        for board in self.query(ArenaWidget):
            board.refresh()
        for board in self.query(SnakeViewWidget):
            board.refresh()

    def action_reset(self) -> None:
        self.history = self.history[:1]
        self.arena.reset()

        self.refresh_boards()

    def action_step(self) -> None:
        self.history.append(copy.deepcopy(self.arena))
        self.arena.step()
        self.refresh_boards()

    def action_undo(self) -> None:
        if len(self.history) > 1:
            self.history.pop()
        self.refresh_boards()

    def action_dump(self) -> None:
        with open("dump.pickle", "wb") as file:
            pickle.dump(self.arena, file)


if __name__ == "__main__":
    app = ArenaApp()
    app.run()
