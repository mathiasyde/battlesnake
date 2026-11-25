import torch
from torch import nn

from battlesnake import SIZE, Direction, Snake, View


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

        with torch.inference_mode():
            logits = self.module(embedding)

        predicted = int(torch.argmax(logits, dim=1).item())
        return Direction.cardinals()[predicted]

    @staticmethod
    def make_view_embedding(view: View) -> torch.Tensor:
        planes = torch.zeros((3, SIZE, SIZE), dtype=torch.float32)
        body_plane, opponents_plane, food_plane = planes

        for x, y in view.body:
            if 0 <= x < SIZE and 0 <= y < SIZE:
                body_plane[y, x] = 1.0

        for body in view.opponents:
            for x, y in body:
                if 0 <= x < SIZE and 0 <= y < SIZE:
                    opponents_plane[y, x] = 1.0

        for x, y in view.foods:
            if 0 <= x < SIZE and 0 <= y < SIZE:
                food_plane[y, x] = 1.0

        return planes.unsqueeze(0)

    # @staticmethod
    # def mimic(teacher: Snake) -> "NeuralSnake":
    #     teacher_direction = teacher.move(state)
    #     teacher_label = Direction.cardinals().index(teacher_direction)


if __name__ == "__main__":
    module = SnakeModule()
    torch.save(module.state_dict(), "neural_snake.pth")

    state_dict = torch.load("neural_snake.pth", map_location="cpu", weights_only=True)
    module.load_state_dict(state_dict)
    module.eval()
