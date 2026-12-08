import uuid

class RoomManager:

    def __init__(self):
        self.rooms = {}
        self.user_rooms = {}

    def create_room(self, user_1, user_2):

        if user_1 in self.user_rooms or user_2 in self.user_rooms:
            return None

        room_id = f"room_{uuid.uuid4()}"
        self.rooms[room_id] = [user_1, user_2]
        self.user_rooms[user_1] = room_id
        self.user_rooms[user_2] = room_id

        return room_id