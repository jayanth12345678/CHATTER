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

    def remove_user_from_room(self, user_id):

        room_id = self.user_rooms.get(user_id)

        if room_id is None:
            return None

        members = self.rooms.get(room_id)

        if members is None:
            return None

        partner_id = next(
            (member for member in members if member != user_id),
            None
        )

        if user_id in members:
            members.remove(user_id)

        self.user_rooms.pop(user_id, None)

        if partner_id is not None:
            self.user_rooms.pop(partner_id, None)

        self.rooms.pop(room_id, None)

        return partner_id