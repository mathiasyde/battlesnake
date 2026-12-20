import os
import time
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

import click
from flask import Flask, request

from battlesnake.snake import Snake
from battlesnake.view import View
from blackout.snake import BlackoutSnake


def load_snake(path: str) -> Snake:
    snake_path = Path(path).resolve()
    if not snake_path.is_file():
        raise FileNotFoundError(f"Snake file not found: {path}")

    spec = spec_from_file_location("selected_snake", snake_path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Could not load snake file: {path}")

    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    snake_types = [
        value
        for value in vars(module).values()
        if isinstance(value, type)
        and value is not Snake
        and issubclass(value, Snake)
        and value.__module__ == module.__name__
    ]
    if len(snake_types) != 1:
        raise ValueError(
            f"Expected exactly one Snake subclass in {path}, found {len(snake_types)}"
        )

    return snake_types[0]()


def serve(snake: Snake) -> None:
    app = Flask(f"battlesnake: {type(snake).__name__}")

    host = "0.0.0.0"
    port = int(os.environ.get("PORT", "8080"))

    @app.route("/")
    def index():
        return {
            "apiVersion": "1",
            "author": "mathiasyde",
            "color": "#888888",
            "head": "default",
            "tail": "default",
        }

    @app.route("/start")
    def start():
        snake.reset(time.monotonic())
        return {}

    @app.route("/move", methods=["POST"])
    def move():
        state = View.from_request(request.json)
        return {"move": snake.move(state).value}

    @app.route("/end")
    def end():
        return {}

    app.run(host=host, port=port, debug=False)


@click.command()
@click.option("--snake", type=str, required=True)
@click.option("--blackout", is_flag=True)
def main(snake: str, blackout: bool) -> None:
    snake_instance = load_snake(snake)

    if blackout:
        snake_instance = BlackoutSnake(snake_instance)

    serve(snake_instance)


if __name__ == "__main__":
    main()
