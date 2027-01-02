# AX-049 제어SW 이상탐지·코드생성 리포트

- 요약: OO 식각장비 제어 SW 제어SW 로그: 6건 중 이상 2건 탐지, 복구 핸들러 코드 생성 완료.

| 시각 | 단계 | 코드 | 응답 | 사유 |
|---|---|---|---:|---|
| 08:00:06 | ETCH_START | E_TIMEOUT | 820.0ms | 에러코드 E_TIMEOUT, 응답지연 820.0ms > 500.0ms |
| 08:00:12 | RF_ON | E_INTERLOCK | 210.0ms | 에러코드 E_INTERLOCK |

## 생성된 복구 핸들러

```python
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

```
