from battlesnake.arena import Arena
from battlesnake.constants import BLACKOUT_VISIBILITY
from battlesnake.position import Position
from battlesnake.view import View


class BlackoutArena(Arena):
    def make_view(self, id: str) -> View:
        head = self.bodies[id][0]

        return View(
            turn=self.turn,
            health=self.healths[id],
            body=[
                segment
                for segment in self.bodies[id]
                if Position.distance(segment, head) <= BLACKOUT_VISIBILITY
            ],
            foods=[
                food
                for food in self.foods
                if self.turn == 0
                or Position.distance(food, head) <= BLACKOUT_VISIBILITY
            ],
            opponents=[
                [
                    segment
                    for segment in body
                    if Position.distance(segment, head) <= BLACKOUT_VISIBILITY
                ]
                for opponent_id, body in self.bodies.items()
                if self.healths[opponent_id] > 0 and opponent_id != id
            ],
        )
