from __future__ import annotations

RETRY_LIMIT = 3
WATCH_CODES = ['E_INTERLOCK', 'E_TIMEOUT']

def handle_event(event: dict) -> str:
    code = event.get('code', 'OK')
    rt = float(event.get('response_ms', 0))
    if code in WATCH_CODES:
        return 'RESET_AND_RETRY' if event.get('retry', 0) < RETRY_LIMIT else 'ALARM_AND_HALT'
    if rt > 500:
        return 'WARN_TIMEOUT'
    return 'CONTINUE'
