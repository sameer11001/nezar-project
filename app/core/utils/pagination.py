from typing import TypeVar, Sequence
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlmodel import select, func
from app.core.utils.response import PagedResponse

T = TypeVar("T")

async def paginate(session: AsyncSession, query, page: int, size: int) -> PagedResponse[T]:
    if page < 1:
        page = 1
    if size < 1:
        size = 10
        
    # Count total elements
    count_query = select(func.count()).select_from(query.subquery())
    total_elements_result = await session.exec(count_query)
    total_elements = total_elements_result.one()
    
    # Calculate pages
    total_pages = (total_elements + size - 1) // size
    
    # Get items
    paginated_query = query.offset((page - 1) * size).limit(size)
    items_result = await session.exec(paginated_query)
    items = items_result.all()
    
    return PagedResponse(
        content=list(items),
        page=page,
        size=size,
        total_elements=total_elements,
        total_pages=total_pages,
        last=(page >= total_pages)
    )
