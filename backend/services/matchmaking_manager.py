class MatchmakingManager:

    def __init__(self):
        self.waiting_queue = []

    def join_queue(self, user_id):
        if user_id not in self.waiting_queue:
            self.waiting_queue.append(user_id)

    def remove_from_queue(self,user_id):
        if user_id in self.waiting_queue:
            self.waiting_queue.remove(user_id)

    def find_match(self):
        if len(self.waiting_queue) >= 2:
            user_1 = self.waiting_queue.pop(0)
            user_2 = self.waiting_queue.pop(0)

            return (user_1,user_2)
        return None