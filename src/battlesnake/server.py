import os
import time

from flask import Flask, request

from battlesnake.snake import Snake
from battlesnake.view import View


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


if __name__ == "__main__":
    from snakes import RulebasedSnake

    serve(RulebasedSnake())
