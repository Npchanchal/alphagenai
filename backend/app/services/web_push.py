"""Browser push (RFC 8291 aes128gcm + RFC 8292 VAPID).

The private key lives in ``{INTELLENS_DATA_DIR}/vapid.json``. Without that
directory the key stays in memory for the process and is not written into the
repository. Without the ``cryptography`` package, sends are stubbed.
"""

from __future__ import annotations

import base64
import json
import logging
import os
from pathlib import Path
from typing import Any, Dict, Optional
from urllib.parse import urlparse

log = logging.getLogger("intellens.push")

_EPHEMERAL: Optional[Dict[str, Any]] = None


def _b64url(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode("ascii")


def _b64url_decode(text: str) -> bytes:
    pad = "=" * (-len(text) % 4)
    return base64.urlsafe_b64decode((text or "") + pad)


def _path() -> Optional[Path]:
    env = os.environ.get("INTELLENS_DATA_DIR", "").strip()
    return Path(env) / "vapid.json" if env else None


def cryptography_ready() -> bool:
    try:
        import cryptography  # noqa: F401
    except ImportError:
        return False
    return True


def _generate() -> Dict[str, Any]:
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric import ec

    key = ec.generate_private_key(ec.SECP256R1())
    private_pem = key.private_bytes(
        serialization.Encoding.PEM,
        serialization.PrivateFormat.PKCS8,
        serialization.NoEncryption(),
    ).decode("ascii")
    public = key.public_key().public_bytes(
        serialization.Encoding.X962,
        serialization.PublicFormat.UncompressedPoint,
    )
    return {"private_pem": private_pem, "public": _b64url(public)}


def load_vapid() -> Optional[Dict[str, Any]]:
    """Return ``{private_pem, public}`` or None when cryptography is missing."""
    global _EPHEMERAL
    if not cryptography_ready():
        return None
    path = _path()
    if path is None:
        if _EPHEMERAL is None:
            _EPHEMERAL = _generate()
        return _EPHEMERAL
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    made = _generate()
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(made), encoding="utf-8")
    tmp.replace(path)
    return made


def public_key() -> Optional[str]:
    held = load_vapid()
    return held["public"] if held else None


def configured() -> bool:
    return public_key() is not None


def _private_key(material: Dict[str, Any]):
    from cryptography.hazmat.primitives import serialization

    return serialization.load_pem_private_key(material["private_pem"].encode("ascii"), password=None)


def _jwt(endpoint: str, material: Dict[str, Any]) -> str:
    import time

    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.asymmetric import ec
    from cryptography.hazmat.primitives.asymmetric.utils import decode_dss_signature

    parsed = urlparse(endpoint)
    audience = f"{parsed.scheme}://{parsed.netloc}"
    subject = os.environ.get("INTELLENS_VAPID_SUBJECT", "mailto:sales@citealpha.com").strip()
    header = _b64url(json.dumps({"typ": "JWT", "alg": "ES256"}, separators=(",", ":")).encode())
    payload = _b64url(
        json.dumps(
            {"aud": audience, "exp": int(time.time()) + 12 * 3600, "sub": subject},
            separators=(",", ":"),
        ).encode()
    )
    signing = f"{header}.{payload}".encode("ascii")
    sig = _private_key(material).sign(signing, ec.ECDSA(hashes.SHA256()))
    r, s = decode_dss_signature(sig)
    raw = r.to_bytes(32, "big") + s.to_bytes(32, "big")
    return f"{header}.{payload}.{_b64url(raw)}"


def encrypt(payload: bytes, client_public: bytes, auth: bytes) -> bytes:
    """aes128gcm body: salt, record size, server public key, ciphertext."""
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import ec
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    from cryptography.hazmat.primitives.kdf.hkdf import HKDF

    server = ec.generate_private_key(ec.SECP256R1())
    server_pub = server.public_key().public_bytes(
        serialization.Encoding.X962,
        serialization.PublicFormat.UncompressedPoint,
    )
    client = ec.EllipticCurvePublicKey.from_encoded_point(ec.SECP256R1(), client_public)
    shared = server.exchange(ec.ECDH(), client)
    salt = os.urandom(16)
    context = b"WebPush: info\x00" + client_public + server_pub
    ikm = HKDF(algorithm=hashes.SHA256(), length=32, salt=auth, info=context).derive(shared)
    cek = HKDF(
        algorithm=hashes.SHA256(), length=16, salt=salt, info=b"Content-Encoding: aes128gcm\x00"
    ).derive(ikm)
    nonce = HKDF(
        algorithm=hashes.SHA256(), length=12, salt=salt, info=b"Content-Encoding: nonce\x00"
    ).derive(ikm)
    record_size = 4096
    plaintext = payload + b"\x02"
    ciphertext = AESGCM(cek).encrypt(nonce, plaintext, None)
    return salt + record_size.to_bytes(4, "big") + bytes([len(server_pub)]) + server_pub + ciphertext


def open_message(body: bytes, client_private_pem: bytes, auth: bytes) -> bytes:
    """Decrypt a body produced by :func:`encrypt`. Used to prove the coding."""
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import ec
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    from cryptography.hazmat.primitives.kdf.hkdf import HKDF

    salt, rest = body[:16], body[16:]
    _rs = int.from_bytes(rest[:4], "big")
    idlen = rest[4]
    server_pub = rest[5 : 5 + idlen]
    ciphertext = rest[5 + idlen :]
    private = serialization.load_pem_private_key(client_private_pem, password=None)
    client_pub = private.public_key().public_bytes(
        serialization.Encoding.X962,
        serialization.PublicFormat.UncompressedPoint,
    )
    server = ec.EllipticCurvePublicKey.from_encoded_point(ec.SECP256R1(), server_pub)
    shared = private.exchange(ec.ECDH(), server)
    context = b"WebPush: info\x00" + client_pub + server_pub
    ikm = HKDF(algorithm=hashes.SHA256(), length=32, salt=auth, info=context).derive(shared)
    cek = HKDF(
        algorithm=hashes.SHA256(), length=16, salt=salt, info=b"Content-Encoding: aes128gcm\x00"
    ).derive(ikm)
    nonce = HKDF(
        algorithm=hashes.SHA256(), length=12, salt=salt, info=b"Content-Encoding: nonce\x00"
    ).derive(ikm)
    plain = AESGCM(cek).decrypt(nonce, ciphertext, None)
    pad = plain.rfind(b"\x02")
    return plain[:pad] if pad >= 0 else plain


def send_push(
    *,
    endpoint: str,
    p256dh: str,
    auth: str,
    payload: Dict[str, Any],
    poster=None,
) -> Dict[str, Any]:
    """POST the encrypted payload. ``poster(url, body, headers) -> status`` replaces the network in tests."""
    parsed = urlparse(endpoint or "")
    if parsed.scheme != "https" or not parsed.netloc:
        return {"status": "error", "detail": "push_endpoint_must_be_https"}
    material = load_vapid()
    if material is None:
        log.info("push_stub endpoint_host=%s", parsed.netloc)
        return {"status": "stubbed", "push": False, "detail": "cryptography_missing"}
    try:
        body = encrypt(
            json.dumps(payload, ensure_ascii=False).encode("utf-8"),
            _b64url_decode(p256dh),
            _b64url_decode(auth),
        )
        token = _jwt(endpoint, material)
        headers = {
            "TTL": "86400",
            "Content-Type": "application/octet-stream",
            "Content-Encoding": "aes128gcm",
            "Authorization": f"vapid t={token},k={material['public']}",
            "User-Agent": "CiteAlpha-Push/1",
        }
        status = (poster or _post)(endpoint, body, headers)
    except Exception as exc:  # noqa: BLE001 — the outbox retries
        log.warning("push_failed host=%s err=%s", parsed.netloc, type(exc).__name__)
        return {"status": "error", "push": True, "detail": type(exc).__name__}
    if 200 <= int(status) < 300:
        return {"status": "sent", "push": True}
    if int(status) in (404, 410):
        return {"status": "error", "push": True, "detail": "subscription_gone", "drop": True}
    return {"status": "error", "push": True, "detail": f"http_{status}"}


def _post(url: str, body: bytes, headers: Dict[str, str]) -> int:
    import urllib.error
    import urllib.request

    class _NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, *args, **kwargs):  # noqa: ANN002
            return None

    req = urllib.request.Request(url, data=body, headers=headers, method="POST")
    opener = urllib.request.build_opener(_NoRedirect)
    try:
        with opener.open(req, timeout=8) as resp:
            return int(resp.status)
    except urllib.error.HTTPError as exc:
        return int(exc.code)
