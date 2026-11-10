from flask import Flask, request
from battlesnake.state import State
from battlesnake.snake import Snake
import os

def serve(snake: Snake) -> None:
    app = Flask("battlesnake")

    host = "0.0.0.0"
    port = int(os.environ.get("PORT", 8080))

    @app.route("/")
    def index():
        return {
            "apiVersion": "1",
            "author": "mathiasyde",
            "color": "#888888",
            "head": "default",
            "tail": "default"
        }

    @app.route("/start")
    def start():
        return {}

    @app.route("/move", methods=["POST"])
    def move():
        state = State.from_request(request.json)
        return {"move": snake.move(state).value}

    @app.route("/end")
    def end():
        return {}

    app.run(host="0.0.0.0", port=port, debug=False)
