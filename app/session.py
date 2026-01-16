import redis
import json
import os

r = redis.from_url(os.getenv("REDIS_URL", "redis://localhost:6379/0"), decode_responses=True)

def get_session(session_id):
    data = r.get(session_id)
    return json.loads(data) if data else []

def save_session(session_id, history):
    r.setex(session_id, 86400, json.dumps(history))