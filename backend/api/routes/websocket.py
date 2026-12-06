from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from services.connection_manager import manager

router = APIRouter(tags=["websocket"])

@router.websocket("/ws/{user_id}")
async def websocket_endpoint(websocket: WebSocket, user_id: str):
    await manager.connect(user_id, websocket)

    try:
        while True:
            message = await websocket.receive_text()
            if user_id == "User_A":
                recipient_id = "User_B"
            else:
                recipient_id = "User_A"
            print(message)
            await manager.send_personal_message(
                f"Server received: {message}",
                recipient_id,
            )

    except WebSocketDisconnect:
        manager.disconnect(user_id)
        print("Client disconnected")