from decimal import Decimal
from typing import Any, Coroutine

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.infra.database import get_session
from app.modules.product.models import Product
from app.modules.product.schemas import ProductResponse
from app.modules.product.service import ProductService

# 定义一个 router
router = APIRouter(prefix="/api/v1/products", tags=["products"])

# ============== 获取Service ==============
# 单独抽取一个函数获取服务层, 因为可能会有很多个接口, 每个接口都去手动 ProductService(session) 太冗余了
async def get_product_service(
    session: AsyncSession = Depends(get_session),
) -> ProductService:
    return ProductService(session)


# response_model：定义返回数据格式
# -> list[ProductResponse]: 声明这个函数的返回值（可有可无, 对于工程项目上来说还是要加上）
@router.get("", response_model=list[ProductResponse])
async def list_products(
    category: str | None = None,
    service: ProductService = Depends(get_product_service),
) -> list[ProductResponse]:
    return await service.list_products(category)


@router.get("/candidates", response_model=list[ProductResponse])
async def list_candidates(
    categories: list[str] = Query(min_length=1),
    premium_min: Decimal | None = None,
    limit_per_category: int = 5,
    service: ProductService = Depends(get_product_service),
) -> list[Product]:
    return await service.list_candidates(
        categories=categories,
        premium_min=premium_min,
        limit_per_category=limit_per_category,
    )
