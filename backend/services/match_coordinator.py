from services.matchmaking_manager import MatchmakingManager
from services.room_manager import RoomManager

class MatchCoordinator:

    def __init__(self):
        self.matchmaking = MatchmakingManager()
        self.room_manager = RoomManager()

    def request_match(self,user_id):
        existing_room_id = self.room_manager.user_rooms.get(user_id)

        if existing_room_id is not None:
            return existing_room_id

        self.matchmaking.join_queue(user_id)


        matched_users = self.matchmaking.find_match()

        if matched_users is None:
            return None

        room_id = self.room_manager.create_room(
            matched_users[0],
            matched_users[1]
        )

        return room_id


coordinator = MatchCoordinator()