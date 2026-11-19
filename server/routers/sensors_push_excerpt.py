# FAS API 서버 routers/sensors.py 중 화재 푸시 발송·알림 자동 해제 부분 발췌
# 2026-09-23 AWS 서버(fas_api 컨테이너)에 적용한 버전. docker cp로 반영 후 재시작했고,
# fire_detected → normal 테스트 요청을 보내 해당 소화기의 알림이 resolved로 바뀌는 것을 DB에서 확인했다.
# 아래는 그때 추가한 부분만 옮긴 것이고, 나머지 sensors.py는 팀 코드라 포함하지 않는다.
# (이전 발췌본은 2026-09-14 학과 서버 컨테이너에 있던 코드였는데, 그 코드를 누가 작성했는지 기록이 없어 교체했다.)

from sqlalchemy import text


# --- 모듈 수준: Expo 푸시 발송 함수 ---
async def _send_expo_push(tokens: list[str], title: str, body: str) -> None:
    """등록된 모든 Expo 푸시 토큰으로 알림을 보낸다. push_tokens는 ORM 모델이 없어 raw SQL로 조회한다."""
    if not tokens:
        return
    messages = [
        {
            "to": t,
            "title": title,
            "body": body,
            "sound": "default",
            "priority": "high",
            "channelId": "fire-alert",
        }
        for t in tokens
    ]
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            await client.post(
                "https://exp.host/--/api/v2/push/send",
                json=messages,
                headers={"Content-Type": "application/json", "Accept": "application/json"},
            )
    except Exception:
        pass


# --- sensor_update() 안: 화재 감지 시 푸시 발송 ---
    # 화재 감지 시 등록된 모든 관리자 앱에 푸시 알림 발송
    # (화재는 지속 감지되는 동안 매 사이클 재발송 — 상태 변화 게이팅 대상에서 제외)
    if body.status == "fire_detected":
        push_tokens = [row[0] for row in db.execute(text("SELECT token FROM push_tokens")).fetchall()]
        if push_tokens:
            asyncio.create_task(_send_expo_push(
                push_tokens, "🔥 화재 감지", f"{e.id} 위치에서 화재가 감지되었습니다."
            ))


# --- sensor_update() 안: 정상 복귀 시 활성 알림 자동 해제 ---
    # 정상 복귀 시 해당 소화기의 미해결 알림을 전부 해제 처리한다.
    # (이걸 안 하면 옛날 알림이 계속 active로 남아 SSE 스냅샷/앱 실시간 상태가 계속 꼬인다.)
    resolved_alerts = []
    if body.status == "normal" and status_changed:
        resolved_alerts = db.query(Alert).filter(
            Alert.extinguisher_id == e.extinguisher_id,
            Alert.status == "active",
        ).all()
        for a in resolved_alerts:
            a.status = "resolved"
        if resolved_alerts:
            db.flush()

    # ...

    db.commit()
    # ...
    for a in resolved_alerts:
        db.refresh(a)


# --- sensor_update() 안: 해제된 알림을 SSE로 전송 ---
    for a in resolved_alerts:
        await broadcaster.publish({
            "type": "alert.resolved",
            "alert": {
                "id":                       f"AL-{a.alert_id:03d}",
                "extinguisher_id":          a.extinguisher_id,
                "extinguisher_display_id":  e.id,
                "zone":                     e.zone.zone_name if e.zone else "",
                "status":                   a.status,
            },
        })
