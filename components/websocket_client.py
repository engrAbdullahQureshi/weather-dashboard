import websockets
import asyncio
import json
from config import WS_URL

def parse_ws_message(raw):
    msg = json.loads(raw)
    return {
        'event_type': msg.get('event_type'),
        'produced_at': msg.get('produced_at'),
        'payload':     msg.get('payload', {})
    }

async def subscribe(topics, location_id=None, on_message=None):
    params = f'topics={topics}&replay=state'
    if location_id is not None:
        params += f'&location_id={location_id}'
    uri = f'{WS_URL}?{params}'
    async with websockets.connect(uri) as ws:
        async for raw in ws:
            data = parse_ws_message(raw)
            if on_message:
                on_message(data)