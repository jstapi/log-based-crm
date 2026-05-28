import re
import unicodedata
from typing import Type, TypeVar, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

ModelType = TypeVar("ModelType")

def slugify(text: str, max_length: int = 100) -> str:
    """
    Convert any string to URL-safe slug.
    """
    if not text:
        return ""

    # Normalize unicode (é -> e, etc.)
    text = unicodedata.normalize("NFKD", text)
    text = text.encode("ascii", "ignore").decode("ascii")

    text = text.lower()

    text = re.sub(r"[^\w\s-]", "", text)          # remove punctuation
    text = re.sub(r"[\s_-]+", "-", text)          # replace spaces/underscores with hyphens
    text = re.sub(r"^-+|-+$", "", text)           # trim hyphens

    if len(text) > max_length:
        text = text[:max_length]
        text = re.sub(r"-+$", "", text)           # remove trailing hyphens after truncation

    return text


async def generate_unique_slug(
    base_text: str,
    model: Type[ModelType],
    session: AsyncSession,
    slug_field: str = "slug",
    max_length: int = 100,
    max_attempts: int = 10,
) -> str:
    """
    Generate a unique slug for a given SQLAlchemy model.
    Returns a unique slug not existing in the DB.
    """
    base_slug = slugify(base_text, max_length=max_length)

    if not base_slug:
        base_slug = "item"

    exists = await _slug_exists(base_slug, model, session, slug_field)
    if not exists:
        return base_slug

    for attempt in range(1, max_attempts + 1):
        candidate = f"{base_slug}-{attempt}"
        if len(candidate) > max_length:
            available = max_length - len(f"-{attempt}")
            candidate = f"{base_slug[:available]}-{attempt}"
        exists = await _slug_exists(candidate, model, session, slug_field)
        if not exists:
            return candidate

    raise ValueError(f"Could not generate unique slug for '{base_text}' after {max_attempts} attempts")


async def _slug_exists(
    slug: str,
    model: Type[ModelType],
    session: AsyncSession,
    slug_field: str,
) -> bool:
    """Check if a slug already exists in the DB."""
    stmt = select(func.count()).select_from(model).where(getattr(model, slug_field) == slug)
    result = await session.execute(stmt)
    count = result.scalar()
    return count > 0