import copy
import pickle

from rich.text import Text
from textual.app import App, ComposeResult, RenderResult
from textual.widget import Widget
from textual.widgets import Footer, Header

from battlesnake.arena import Arena
from battlesnake.constants import SIZE
from battlesnake.health import Eliminated
from battlesnake.position import Position
from blackout.arena import BlackoutArena
from blackout.heuristic import BlackoutSnake
from snakes.greedy import GreedySnake
from snakes.heuristic import HeuristicSnake
from snakes.random import RandomSnake
from snakes.rulebased import RulebasedSnake


class ArenaWidget(Widget):
    CSS = """
        Widget {
            width: 11;
            height: 11;
        }
    """

    COLORS = ["red", "green", "yellow", "purple"]

    def __init__(self, fetch):
        super().__init__()
        self.fetch = fetch

    def render(self) -> RenderResult:
        result = Text()
        arena = self.fetch()

        snake_positions = {
            segment: (i, j, id)
            for i, (id, body) in sorted(
                enumerate(arena.bodies.items()),
                key=lambda entry: arena.is_alive(entry[1][0]),
            )
            for j, segment in enumerate(body)
        }

        for y in range(SIZE - 1, -1, -1):
            for x in range(SIZE):
                position = Position(x, y)

                snake = snake_positions.get(position)
                is_food = position in arena.foods

                if snake is not None:
                    color, _index, id = snake

                    is_alive = arena.is_alive(id)
                    color = ArenaWidget.COLORS[color]

                    result.append("██", style=f"{color} {'' if is_alive else 'dim'}")
                elif is_food:
                    result.append("██", style="white")
                else:
                    result.append("░░", style="dim white")

            result.append("\n")

        return result


class ArenaApp(App):
    history: list[Arena]

    CSS = """
        Screen {
            align: center middle;
        }
    """

    def __init__(self):
        super().__init__()
        self.history = [BlackoutArena()]

        self.arena.add_player(BlackoutSnake(HeuristicSnake()))
        self.arena.add_player(BlackoutSnake(RulebasedSnake()))
        # self.arena.add_player(RandomSnake())
        # self.arena.add_player(GreedySnake())
        # self.arena.add_player(RulebasedSnake())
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
        yield ArenaWidget(lambda: self.arena)
        yield Footer()

    def action_reset(self) -> None:
        self.history = self.history[:1]
        self.arena.reset()

        self.refresh()
        self.query_one(ArenaWidget).refresh()

    def action_step(self) -> None:
        self.history.append(copy.deepcopy(self.arena))
        self.arena.step()
        self.query_one(ArenaWidget).refresh()

    def action_undo(self) -> None:
        if len(self.history) > 1:
            self.history.pop()
        self.refresh()
        self.query_one(ArenaWidget).refresh()

    def action_dump(self) -> None:
        with open("dump.pickle", "wb") as file:
            pickle.dump(self.arena, file)


if __name__ == "__main__":
    app = ArenaApp()
    app.run()
