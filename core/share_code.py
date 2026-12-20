"""작품 JSON을 짧은 공유 코드로 변환합니다."""

import base64
import json
import zlib
from typing import Any


def encode_share_code(data: Any) -> str:
    raw = json.dumps(data, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    compressed = zlib.compress(raw)
    return base64.urlsafe_b64encode(compressed).decode("ascii").rstrip("=")


def decode_share_code(code: str) -> dict[str, Any]:
    text = code.strip()
    if not text or len(text) > 20_000:
        raise ValueError("공유 코드가 올바르지 않아요.")
    padded = text + "=" * (-len(text) % 4)
    try:
        compressed = base64.urlsafe_b64decode(padded.encode("ascii"))
        raw = zlib.decompress(compressed)
        data = json.loads(raw.decode("utf-8"))
    except Exception as exc:
        raise ValueError("공유 코드를 읽을 수 없어요.") from exc
    if not isinstance(data, dict):
        raise ValueError("공유 코드의 작품 형식이 아니에요.")
    return data
