"""إرسال إشعارات Firebase عبر واجهة HTTP v1 باستخدام حساب الخدمة."""

import base64
import json
import logging
import time
from enum import StrEnum
from pathlib import Path

import httpx
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding

from app.core.config import settings

logger = logging.getLogger(__name__)

_TOKEN_URL = "https://oauth2.googleapis.com/token"
_FCM_SCOPE = "https://www.googleapis.com/auth/firebase.messaging"
_FCM_SEND_URL = "https://fcm.googleapis.com/v1/projects/{project_id}/messages:send"
_ACCESS_TOKEN_LIFETIME_SECONDS = 3600
_ACCESS_TOKEN_SKEW_SECONDS = 60
_HTTP_TIMEOUT_SECONDS = 10.0
_ERROR_LOG_LIMIT = 300
_TURN_CHANNEL_ID = "qms_turns"
_UPDATE_CHANNEL_ID = "qms_updates"

_cached_token: str | None = None
_cached_expiry: float = 0
_account: dict | None = None
_account_loaded = False


class FcmResult(StrEnum):
    SENT = "sent"
    INVALID_TOKEN = "invalid_token"
    DISABLED = "disabled"
    FAILED = "failed"


def _b64(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode("ascii")


def _load_account() -> dict | None:
    """قراءة ملف حساب الخدمة مرة واحدة. غيابه يعطّل الإرسال دون إسقاط الطلب."""
    global _account, _account_loaded
    if _account_loaded:
        return _account

    _account_loaded = True
    path = Path(settings.fcm_service_account_file)
    if not path.is_file():
        logger.info("FCM معطّل: ملف حساب الخدمة غير موجود في %s", path)
        return None

    _account = json.loads(path.read_text(encoding="utf-8"))
    return _account


def _sign_assertion(account: dict) -> str:
    issued_at = int(time.time())
    header = _b64(json.dumps({"alg": "RS256", "typ": "JWT"}, separators=(",", ":")).encode())
    claims = {
        "iss": account["client_email"],
        "scope": _FCM_SCOPE,
        "aud": _TOKEN_URL,
        "iat": issued_at,
        "exp": issued_at + _ACCESS_TOKEN_LIFETIME_SECONDS,
    }
    payload = _b64(json.dumps(claims, separators=(",", ":")).encode())
    signing_input = f"{header}.{payload}".encode()
    private_key = serialization.load_pem_private_key(
        account["private_key"].encode(), password=None
    )
    signature = private_key.sign(signing_input, padding.PKCS1v15(), hashes.SHA256())
    return f"{header}.{payload}.{_b64(signature)}"


async def _access_token(client: httpx.AsyncClient, account: dict) -> str:
    global _cached_token, _cached_expiry
    if _cached_token is not None and time.time() < _cached_expiry:
        return _cached_token

    response = await client.post(
        _TOKEN_URL,
        data={
            "grant_type": "urn:ietf:params:oauth:grant-type:jwt-bearer",
            "assertion": _sign_assertion(account),
        },
    )
    response.raise_for_status()
    body = response.json()
    _cached_token = body["access_token"]
    expires_in = int(body.get("expires_in", _ACCESS_TOKEN_LIFETIME_SECONDS))
    _cached_expiry = time.time() + expires_in - _ACCESS_TOKEN_SKEW_SECONDS
    return _cached_token


def _message(
    token: str,
    title: str,
    body: str,
    data: dict[str, str],
    event: str,
    urgent: bool,
) -> dict:
    channel_id = _TURN_CHANNEL_ID if urgent else _UPDATE_CHANNEL_ID
    return {
        "token": token,
        "notification": {"title": title, "body": body},
        "data": data,
        "android": {
            "priority": "HIGH" if urgent else "NORMAL",
            "collapse_key": event,
            "notification": {
                "channel_id": channel_id,
                "tag": event,
                "sound": "default",
                "default_sound": True,
                "notification_priority": "PRIORITY_MAX" if urgent else "PRIORITY_HIGH",
                "visibility": "PUBLIC",
            },
        },
    }


def _drop_cached_token() -> None:
    global _cached_token
    _cached_token = None


def _is_invalid_token(response: httpx.Response) -> bool:
    if response.status_code not in (400, 404):
        return False
    try:
        error = response.json().get("error", {})
    except ValueError:
        return False
    details = error.get("details", [])
    if any(item.get("errorCode") == "UNREGISTERED" for item in details):
        return True
    return "registration token" in str(error.get("message", "")).lower()


async def _post_message(account: dict, payload: dict) -> httpx.Response:
    url = _FCM_SEND_URL.format(project_id=account["project_id"])
    async with httpx.AsyncClient(timeout=_HTTP_TIMEOUT_SECONDS) as client:
        access_token = await _access_token(client, account)
        return await client.post(
            url,
            json=payload,
            headers={"Authorization": f"Bearer {access_token}"},
        )


async def send_message(
    token: str,
    title: str,
    body: str,
    data: dict[str, str],
    event: str,
    urgent: bool,
) -> FcmResult:
    """إرسال إشعار واحد. الرمز غير المسجّل يُعاد للمتصل ليعطّل الجهاز."""
    account = _load_account()
    if account is None:
        logger.info("FCM معطّل: %s — %s", title, body)
        return FcmResult.DISABLED

    payload = {"message": _message(token, title, body, data, event, urgent)}
    try:
        response = await _post_message(account, payload)
    except httpx.HTTPError as error:
        logger.warning("فشل إرسال FCM: %s", error)
        return FcmResult.FAILED

    if response.status_code == 200:
        return FcmResult.SENT
    if response.status_code == 401:
        _drop_cached_token()
    if _is_invalid_token(response):
        return FcmResult.INVALID_TOKEN

    logger.warning(
        "رفض FCM الإشعار: %s %s",
        response.status_code,
        response.text[:_ERROR_LOG_LIMIT],
    )
    return FcmResult.FAILED
