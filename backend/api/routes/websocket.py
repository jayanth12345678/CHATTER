
from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from services.connection_manager import manager
from services.match_coordinator import coordinator

router = APIRouter(tags=["websocket"])


@router.websocket("/ws/{user_id}")
async def websocket_endpoint(websocket: WebSocket, user_id: str):
    await manager.connect(user_id, websocket)

    # Request matchmaking immediately after connection
    room_id = coordinator.request_match(user_id)
    print(f"{user_id} assigned to room: {room_id}")

    if room_id:
        members = coordinator.room_manager.rooms[room_id]
        print("Matched users:", members)

    try:
        while True:
            message = await websocket.receive_text()
            room_id = coordinator.room_manager.user_rooms.get(user_id)
            members = coordinator.room_manager.rooms.get(room_id, [])

            recipient_id = next(
                (member for member in members if member != user_id),
                None
            )


            print(message)

            delivered = await manager.send_personal_message(
                message,
                recipient_id,
            )

            if not delivered:
                await websocket.send_text("Recipient is currently offline.")

    except WebSocketDisconnect:
        manager.disconnect(user_id, websocket)
        print("Client disconnected")
