import itertools

import torch
from torch import nn

from battlesnake import SIZE, Arena, Direction, Position, Snake, View
from snakes.random import RandomSnake
from snakes.rulebased import RulebasedSnake


def body_gradient(i: int) -> float:
    """
    Map the snake body to a gradient for the CNN.
    The head is 1.0 (bright) while the rest of the body decreases from 0.5 in brightness, making a stark contrast between the head and rest of the body
    """
    if i == 0:
        return 1.0

    r = SIZE * SIZE + 1
    return 0.5 / (1.0 - r) * (i - r)


class SnakeModule(nn.Module):
    def __init__(self, n_channels: int = 3, n_outputs: int = 4):
        super().__init__()

        self.features = nn.Sequential(
            nn.Conv2d(n_channels, 32, kernel_size=3, padding=1),
            nn.ReLU(),
            nn.Conv2d(32, 64, kernel_size=3, padding=1),
            nn.ReLU(),
            nn.AdaptiveAvgPool2d((1, 1)),
        )

        self.classifier = nn.Linear(64, n_outputs)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        x = self.features(x)
        return self.classifier(torch.flatten(x, start_dim=1))


class NeuralSnake(Snake):
    def __init__(self):
        super().__init__()
        self.module = SnakeModule()
        self.module.eval()

    def move(self, view: View) -> Direction:
        embedding = self.make_view_embedding(view)
        self.module.eval()

        with torch.inference_mode():
            logits = self.module(embedding)

        predicted = int(torch.argmax(logits, dim=1).item())
        return Direction.cardinals()[predicted]

    @staticmethod
    def make_view_embedding(view: View) -> torch.Tensor:
        planes = torch.zeros((3, SIZE, SIZE), dtype=torch.float32)
        body_plane, opponents_plane, food_plane = planes

        for i, (x, y) in enumerate(view.body):
            if 0 <= x < SIZE and 0 <= y < SIZE:
                body_plane[y, x] = body_gradient(i)

        for opponent in view.opponents:
            for i, (x, y) in enumerate(opponent):
                if 0 <= x < SIZE and 0 <= y < SIZE:
                    opponents_plane[y, x] = body_gradient(i)

        for x, y in itertools.product(range(SIZE), range(SIZE)):
            position = Position(x, y)
            food_plane[y, x] = min(
                Position.distance(position, food) for food in view.foods
            )

        return planes.unsqueeze(0)

    @staticmethod
    def mimic(teacher: Snake, iters: int = 1000, lr: float = 1e-3) -> NeuralSnake:
        mimic = NeuralSnake()
        mimic.module.train()

        optimizer = torch.optim.Adam(mimic.module.parameters(), lr=lr)
        loss_fn = nn.CrossEntropyLoss()

        for _ in range(iters):
            arena = Arena()
            player = arena.add_player(teacher)

            _opponent1 = arena.add_player(RandomSnake())
            _opponent2 = arena.add_player(RandomSnake())
            _opponent3 = arena.add_player(RandomSnake())

            arena.reset()

            embeddings = []
            labels = []

            while True:
                view = arena.make_view(player)
                embedding = NeuralSnake.make_view_embedding(view)

                teacher_move = teacher.move(view)

                embeddings.append(embedding)
                labels.append(Direction.cardinals().index(teacher_move))

                arena.step()
                if not arena.is_alive(player):
                    break

            inputs = torch.cat(embeddings, dim=0)  # [batch_size, 3, SIZE, SIZE]
            targets = torch.tensor(labels, dtype=torch.long)  # [batch_size]

            logits = mimic.module(inputs)
            loss = loss_fn(logits, targets)

            optimizer.zero_grad()
            loss.backward()
            optimizer.step()

        return mimic


if __name__ == "__main__":
    mimic = NeuralSnake.mimic(RulebasedSnake())
    torch.save(mimic.module.state_dict(), "neural_snake.pth")

#     module = SnakeModule()
#     torch.save(module.state_dict(), "neural_snake.pth")
#
#     state_dict = torch.load("neural_snake.pth", map_location="cpu", weights_only=True)
#     module.load_state_dict(state_dict)
#     module.eval()
