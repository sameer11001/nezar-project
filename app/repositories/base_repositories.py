from typing import Any, Dict, Generic, List, Optional, Sequence, Type, TypeVar
from uuid import UUID
from sqlalchemy import inspect as sa_inspect

from sqlalchemy import func, select as sa_select
from sqlalchemy.exc import SQLAlchemyError
from sqlmodel import SQLModel, col, select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.core.exceptions.business_exceptions import (
    DataBaseException,
    DatabaseIntegrityException,
    
)
from app.core.exceptions.http_exceptions import NotFoundException

T = TypeVar("T", bound=SQLModel)

class OffsetPage(SQLModel, Generic[T]):
    """Result wrapper for offset/limit pagination."""
    items: List[T]
    total: int
    offset: int
    limit: int
    has_next: bool
    has_prev: bool


class CursorPage(SQLModel, Generic[T]):
    items: List[T]
    next_cursor: Optional[Any]   
    has_next: bool


# ---------------------------------------------------------------------------
# Base repository
# ---------------------------------------------------------------------------

class BaseRepository(Generic[T]):

    def __init__(self, model: Type[T], session: AsyncSession) -> None:
        self.model = model
        self.session = session

    def _pk_column(self):
        mapper = sa_inspect(self.model)
        pk_cols = mapper.mapper.primary_key
        if not pk_cols:
            raise RuntimeError(f"{self.model.__name__} has no primary key column.")
        return pk_cols[0]

    async def get_by_id(self, id: UUID) -> T:

        try:
            obj = await self.session.get(self.model, id)
        except SQLAlchemyError as exc:
            raise DataBaseException(str(exc)) from exc

        if obj is None:
            raise NotFoundException(
                f"{self.model.__name__} with id={id} not found."
            )
        return obj

    async def get_optional_by_id(self, id: UUID) -> Optional[T]:
        try:
            return await self.session.get(self.model, id)
        except SQLAlchemyError as exc:
            raise DataBaseException(str(exc)) from exc

    async def get_all(
        self,
        *,
        offset: int = 0,
        limit: Optional[int] = None,
    ) -> List[T]:
        """Return rows, optionally constrained by offset/limit."""
        try:
            statement = select(self.model).offset(offset)
            if limit is not None:
                statement = statement.limit(limit)
            result = await self.session.exec(statement)
            return list(result.all())
        except SQLAlchemyError as exc:
            raise DataBaseException(str(exc)) from exc

    async def create(self, obj: T, *, commit: bool = True) -> T:

        try:
            self.session.add(obj)
            if commit:
                await self.session.commit()
                await self.session.refresh(obj)
            else:
                await self.session.flush()   # assign DB-generated values (id, etc.)
            return obj
        except SQLAlchemyError as exc:
            await self.session.rollback()
            if "unique" in str(exc).lower() or "duplicate" in str(exc).lower():
                raise DatabaseIntegrityException(
                    message="Entity already exists",
                    details={"error": str(exc)},
                ) from exc
            raise DataBaseException(str(exc)) from exc

    async def bulk_insert(self, objects: List[T], *, commit: bool = True) -> List[T]:
        try:
            self.session.add_all(objects)
            if commit:
                await self.session.commit()
                for obj in objects:
                    await self.session.refresh(obj)
            else:
                await self.session.flush()
            return objects
        except SQLAlchemyError as exc:
            await self.session.rollback()
            raise DataBaseException(str(exc)) from exc

    async def update(self, id: UUID, data: Dict[str, Any] | SQLModel, *, commit: bool = True) -> T:
        """
        Partial update — only fields present in *data* are written.

        Accepts either:
          • a plain dict           {"name": "Alice", "age": 30}
          • a Pydantic/SQLModel    UpdateSchema(name="Alice")

        The previous implementation re-opened the session context-manager
        inside the method, which caused "already closed / detached" errors.
        This version works directly on the injected session.
        """
        try:
            obj = await self.session.get(self.model, id)
        except SQLAlchemyError as exc:
            raise DataBaseException(str(exc)) from exc

        if obj is None:
            raise NotFoundException(
                f"{self.model.__name__} with id={id} not found."
            )

        # Normalise input ------------------------------------------------
        if isinstance(data, SQLModel):
            update_dict: Dict[str, Any] = data.model_dump(exclude_unset=True)
        elif hasattr(data, "model_dump"):          # Pydantic v2 BaseModel
            update_dict = data.model_dump(exclude_unset=True)
        elif hasattr(data, "dict"):                # Pydantic v1 BaseModel
            update_dict = data.dict(exclude_unset=True)
        else:
            update_dict = dict(data)               # plain dict / mapping

        if not update_dict:
            return obj   # nothing to do

        # Apply -----------------------------------------------------------
        for key, value in update_dict.items():
            if not hasattr(obj, key):
                continue    # silently skip unknown fields (safer than raising)
            setattr(obj, key, value)

        try:
            self.session.add(obj)
            if commit:
                await self.session.commit()
                await self.session.refresh(obj)
            else:
                await self.session.flush()
            return obj
        except SQLAlchemyError as exc:
            await self.session.rollback()
            raise DataBaseException(str(exc)) from exc

    async def delete(self, id: UUID, *, commit: bool = True) -> None:
        """Hard-delete a record. Raises EntityNotFoundException if absent."""
        obj = await self.get_by_id(id)   # already raises the right exception

        try:
            await self.session.delete(obj)
            if commit:
                await self.session.commit()
            else:
                await self.session.flush()
        except SQLAlchemyError as exc:
            await self.session.rollback()
            raise DataBaseException(str(exc)) from exc

    async def soft_delete(self, id: UUID, *, commit: bool = True) -> T:
        obj = await self.get_by_id(id)

        if not hasattr(obj, "is_deleted"):
            raise DataBaseException(
                message=f"{self.model.__name__} does not support soft delete",
                details={"reason": "Missing 'is_deleted' field"},
            )

        setattr(obj, "is_deleted", True)

        try:
            self.session.add(obj)
            if commit:
                await self.session.commit()
                await self.session.refresh(obj)
            else:
                await self.session.flush()
            return obj
        except SQLAlchemyError as exc:
            await self.session.rollback()
            raise DataBaseException(str(exc)) from exc

    async def bulk_soft_delete(self, ids: List[UUID], *, commit: bool = True) -> int:
        try:
            statement = select(self.model).where(self.model.id.in_(ids))  # type: ignore[attr-defined]
            result = await self.session.exec(statement)
            objects = result.all()

            count = 0
            for obj in objects:
                if hasattr(obj, "is_deleted"):
                    setattr(obj, "is_deleted", True)
                    self.session.add(obj)
                    count += 1

            if commit and count > 0:
                await self.session.commit()
            elif count > 0:
                await self.session.flush()

            return count
        except SQLAlchemyError as exc:
            await self.session.rollback()
            raise DataBaseException(str(exc)) from exc

    async def exists(self, id: UUID) -> bool:
        try:
            return await self.get_optional_by_id(id) is not None
        except Exception:
            return False

    async def count(self, **filters: Any) -> int:
        try:
            statement = select(self.model)
            for field, value in filters.items():
                if hasattr(self.model, field):
                    statement = statement.where(getattr(self.model, field) == value)

            result = await self.session.exec(statement)
            return len(result.all())
        except SQLAlchemyError as exc:
            raise DataBaseException(str(exc)) from exc

    # ------------------------------------------------------------------
    # Pagination — offset / limit
    # ------------------------------------------------------------------

    async def get_page(
        self,
        *,
        offset: int = 0,
        limit: int = 20,
        filters: Optional[Sequence[Any]] = None,
    ) -> OffsetPage[T]:
        """
        Classic offset/limit pagination with a total count.

        Parameters
        ----------
        offset  : number of rows to skip
        limit   : max rows to return
        filters : list of SQLAlchemy/SQLModel WHERE clauses
                  e.g. [User.is_active == True, User.role == "admin"]
        """
        try:
            base_stmt = select(self.model)
            count_stmt = sa_select(func.count()).select_from(self.model)

            if filters:
                for f in filters:
                    base_stmt = base_stmt.where(f)
                    count_stmt = count_stmt.where(f)

            total: int = (await self.session.exec(count_stmt)).one()  # type: ignore[arg-type]

            paged_stmt = base_stmt.offset(offset).limit(limit)
            items = list((await self.session.exec(paged_stmt)).all())

        except SQLAlchemyError as exc:
            raise DataBaseException(str(exc)) from exc

        return OffsetPage(
            items=items,
            total=total,
            offset=offset,
            limit=limit,
            has_next=(offset + limit) < total,
            has_prev=offset > 0,
        )

    # ------------------------------------------------------------------
    # Pagination — cursor-based  (keyset pagination)
    # ------------------------------------------------------------------

    async def get_cursor_page(
        self,
        *,
        cursor_value: Optional[Any] = None,
        cursor_column: Optional[str] = None,
        limit: int = 20,
        filters: Optional[Sequence[Any]] = None,
    ) -> CursorPage[T]:
        """
        Cursor / keyset pagination — stable and efficient on large tables.

        Parameters
        ----------
        cursor_value  : the last seen value of the cursor column
                        (None means "start from the beginning")
        cursor_column : name of the model attribute to paginate by
                        (defaults to the first primary-key column)
        limit         : max rows per page
        filters       : additional WHERE clauses

        The cursor column MUST be indexed and monotonically ordered
        (created_at, id, sequence_number, etc.).

        Example
        -------
        # First page
        page = await repo.get_cursor_page(limit=20)

        # Next page — pass the cursor returned by the previous call
        if page.has_next:
            page2 = await repo.get_cursor_page(
                cursor_value=page.next_cursor, limit=20
            )
        """
        try:
            # Resolve cursor column -----------------------------------------
            if cursor_column:
                col_attr = getattr(self.model, cursor_column)
            else:
                # Fall back to the first PK column name
                pk_col_name = self._pk_column().name
                col_attr = getattr(self.model, pk_col_name)

            stmt = select(self.model)

            if filters:
                for f in filters:
                    stmt = stmt.where(f)

            if cursor_value is not None:
                stmt = stmt.where(col(col_attr) > cursor_value)

            # Fetch one extra row to know whether a next page exists --------
            stmt = stmt.order_by(col_attr).limit(limit + 1)

            rows = list((await self.session.exec(stmt)).all())

        except SQLAlchemyError as exc:
            raise DataBaseException(str(exc)) from exc

        has_next = len(rows) > limit
        items = rows[:limit]

        next_cursor: Optional[Any] = None
        if has_next and items:
            cursor_attr_name = cursor_column or self._pk_column().name
            next_cursor = getattr(items[-1], cursor_attr_name)

        return CursorPage(
            items=items,
            next_cursor=next_cursor,
            has_next=has_next,
        )
