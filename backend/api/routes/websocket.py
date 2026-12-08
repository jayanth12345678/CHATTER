
import json

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from services.connection_manager import manager
from services.match_coordinator import coordinator

router = APIRouter(tags=["websocket"])


@router.websocket("/ws/{user_id}")
async def websocket_endpoint(websocket: WebSocket, user_id: str):
    await manager.connect(user_id, websocket)

    # Check whether this user already belongs to a room
    existing_room_id = coordinator.room_manager.user_rooms.get(user_id)

    # Request matchmaking immediately after connection
    room_id = coordinator.request_match(user_id)

    print(f"{user_id} assigned to room: {room_id}")

    # Notify both users only when a new room is created
    if room_id is not None and existing_room_id is None:
        members = coordinator.room_manager.rooms[room_id]

        print("Matched users:", members)

        for member_id in members:
            await manager.send_personal_message(
                "You are now connected with a stranger.",
                member_id,
            )

    try:
        while True:
            message = await websocket.receive_text()

            message_data = json.loads(message)
            message_type = message_data.get("type")

            print("Received message type:", message_type)
            if message_type == "end_chat":
                partner_id = coordinator.room_manager.remove_user_from_room(user_id)

                if partner_id:
                    await manager.send_personal_message(
                        "The other user has ended the conversation.",
                        partner_id,
                    )

                await websocket.send_text("You have ended the conversation.")

                continue
            # Handle request for a new stranger
            if message_type == "find_new_stranger":
                print(f"{user_id} requested another stranger")

                # Check whether the user is currently in a room
                existing_room_id = coordinator.room_manager.user_rooms.get(user_id)

                # Leave the current room if one exists
                if existing_room_id is not None:
                    partner_id = coordinator.room_manager.remove_user_from_room(user_id)

                    if partner_id:
                        await manager.send_personal_message(
                            "The other user has left the conversation.",
                            partner_id,
                        )

                # Request a new match
                room_id = coordinator.request_match(user_id)

                if room_id is None:
                    await websocket.send_text("Waiting for a stranger...")
                else:
                    members = coordinator.room_manager.rooms[room_id]

                    for member_id in members:
                        await manager.send_personal_message(
                            "You are now connected with a stranger.",
                            member_id,
                        )

                continue

            # Handle ordinary chat messages
            if message_type == "chat":
                content = message_data.get("content")

                if not isinstance(content, str) or not content.strip():
                    await websocket.send_text("Message content cannot be empty.")
                    continue

                room_id = coordinator.room_manager.user_rooms.get(user_id)

                if room_id is None:
                    await websocket.send_text(
                        "You are not currently in a chat room."
                    )
                    continue

                members = coordinator.room_manager.rooms.get(room_id, [])

                recipient_id = next(
                    (member for member in members if member != user_id),
                    None,
                )

                if recipient_id is None:
                    await websocket.send_text(
                        "Your chat partner is unavailable."
                    )
                    continue

                delivered = await manager.send_personal_message(
                    content,
                    recipient_id,
                )

                if not delivered:
                    await websocket.send_text(
                        "Recipient is currently offline."
                    )

    except WebSocketDisconnect:
        removed = manager.disconnect(user_id, websocket)

        if removed:
            coordinator.matchmaking.remove_from_queue(user_id)

            partner_id = coordinator.room_manager.remove_user_from_room(user_id)

            print(f"{user_id} disconnected and removed from waiting queue")

            if partner_id:
                await manager.send_personal_message(
                    "The other user has left the conversation.",
                    partner_id,
                )

        print("Client disconnected")
