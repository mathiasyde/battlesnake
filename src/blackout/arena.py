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
                for food, turn in self.foods.items()
                if turn == self.turn
                or Position.distance(food, head) <= BLACKOUT_VISIBILITY
            ],
            opponents={
                opponent_id: [
                    segment
                    for segment in body
                    if Position.distance(segment, head) <= BLACKOUT_VISIBILITY
                ]
                for opponent_id, body in self.bodies.items()
                if self.is_alive(opponent_id) and opponent_id != id
            },
        )
