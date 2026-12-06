"""Session business logic: token, hashing, persistence."""

import hashlib
import secrets
from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from db.connection import engine
from models.entities import AnonymousSession, Consent
from schemas.session import SessionRequest, SessionResponse

_ADJECTIVES = ("Sunny", "Quiet", "Brave", "Merry", "Clever", "Cosy")
_ANIMALS = ("Otter", "Panda", "Fox", "Koala", "Heron", "Finch")


def make_display_name() -> str:
    """A friendly throwaway name — no personal data."""
    return f"{secrets.choice(_ADJECTIVES)}{secrets.choice(_ANIMALS)}{secrets.randbelow(900) + 100}"


def hash_token(token: str) -> str:
    """A leaked database must not hand an attacker a working cookie."""
    return hashlib.sha256(token.encode()).hexdigest()


async def create_session(payload: SessionRequest) -> tuple[SessionResponse, str]:
    """Accept the rules, persist both rows together, return response data + raw token."""
    token = secrets.token_urlsafe(32)

    async with AsyncSession(engine) as db:
        consent = Consent(
            terms_version=payload.terms_version,
            privacy_version=payload.privacy_version,
            age_confirmed=payload.age_confirmed,
        )
        db.add(consent)
        await db.flush()  # send INSERT so consent.id exists for the foreign key

        session = AnonymousSession(
            token_hash=hash_token(token),
            display_name=make_display_name(),
            consent_id=consent.id,
        )
        db.add(session)
        await db.flush()
        # Read before commit: SQLAlchemy expires objects after commit.
        result = SessionResponse(
            session_id=str(session.id),
            display_name=session.display_name,
            status=session.status,
        )
        await db.commit()

    # The router decides what to do with the raw token (an HttpOnly cookie).
    return result, token


async def get_session_by_token(token: str) -> SessionResponse | None:
    """Recognise a returning browser by its token hash and refresh last_seen_at."""
    async with AsyncSession(engine) as db:
        result = await db.execute(
            select(AnonymousSession).where(
                AnonymousSession.token_hash == hash_token(token),
                AnonymousSession.status == "active",
            )
        )
        session = result.scalar_one_or_none()
        if session is None:
            return None

        # A request is proof the visitor is still here. Later a cleanup job can
        # end sessions whose last_seen_at has gone stale.
        session.last_seen_at = datetime.now(UTC)

        response = SessionResponse(
            session_id=str(session.id),
            display_name=session.display_name,
            status=session.status,
        )
        await db.commit()
        return response
