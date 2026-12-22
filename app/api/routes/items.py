from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.item import Item
from app.models.user import User
from app.schemas.item import DeleteAllResponse, ItemCreate, ItemResponse, ItemUpdate

router = APIRouter(prefix="/items", tags=["items"])


async def _get_user_item_or_404(
    db: AsyncSession,
    item_id: UUID,
    user_id: UUID,
) -> Item:
    """Fetch a user-owned item by ID or raise HTTP 404."""
    result = await db.execute(
        select(Item).where(Item.id == item_id, Item.user_id == user_id)
    )
    item = result.scalar_one_or_none()
    if item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Item not found",
        )
    return item


@router.get("", response_model=list[ItemResponse])
async def list_items(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> list[Item]:
    """Return all items owned by the authenticated user ordered newest first."""
    result = await db.execute(
        select(Item)
        .where(Item.user_id == current_user.id)
        .order_by(Item.created_at.desc())
    )
    return list(result.scalars().all())


@router.post("", response_model=ItemResponse, status_code=status.HTTP_201_CREATED)
async def create_item(
    payload: ItemCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> Item:
    """Create and persist a new item for the authenticated user."""
    item = Item(user_id=current_user.id, text=payload.text, completed=False)
    db.add(item)
    await db.commit()
    await db.refresh(item)
    return item


@router.get("/{item_id}", response_model=ItemResponse)
async def get_item(
    item_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> Item:
    """Return a single item owned by the authenticated user."""
    return await _get_user_item_or_404(db, item_id, current_user.id)


@router.patch("/{item_id}", response_model=ItemResponse)
@router.put("/{item_id}", response_model=ItemResponse)
async def update_item(
    item_id: UUID,
    payload: ItemUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> Item:
    """Update an existing item's text and/or completion status."""
    item = await _get_user_item_or_404(db, item_id, current_user.id)
    if payload.text is not None:
        item.text = payload.text
    if payload.completed is not None:
        item.completed = payload.completed
    await db.commit()
    await db.refresh(item)
    return item


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_item(
    item_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> None:
    """Delete an item owned by the authenticated user."""
    item = await _get_user_item_or_404(db, item_id, current_user.id)
    await db.delete(item)
    await db.commit()


@router.delete("", response_model=DeleteAllResponse)
async def clear_items(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> DeleteAllResponse:
    """Delete all items owned by the authenticated user."""
    result = await db.execute(delete(Item).where(Item.user_id == current_user.id))
    await db.commit()
    return DeleteAllResponse(deleted=result.rowcount or 0)
