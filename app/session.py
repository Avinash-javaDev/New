# app/session.py
_sessions = {}

def get_session(session_id):
    return _sessions.get(session_id, [])

def save_session(session_id, history):
    _sessions[session_id] = history