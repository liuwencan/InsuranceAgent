from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.product.models import Product


class ProductRepository:

    # ProductService类中定义了两个属性 session
    # 这个其实相当于是一个构造函数, service层可以传一个值过来获取一个ProductService类的实例
    def __init__(self, session: AsyncSession):
        self.session = session

    # 类中的第一个参数一般是self, 表示的是实例本身, 在调用方法的话一般不用传, python底层会帮你自动把实例传进来
    async def find_by_category(
        self,
        category: str | None = None,
    ) -> list[Product]:
        # 1.组装查询条件
        # 1.1.默认只查询active状态的产品
        conditions = [Product.status == "active"]
        # 1.2.如果有category，则添加category过滤
        if category:
            conditions.append(Product.category == category)

        # 2.查询产品列表
        products = await self.session.scalars(
            select(Product)
            .where(*conditions)
            .order_by(Product.id.asc())
        )
        return products.all()


    async def find_limited_by_category(
            self,
            category: str,
            premium_min: Decimal | None,
            limit: int,
    ) -> list[Product]:
        # 构造Where表达式 -> WHERE status = 'active' AND category = '医疗'
        conditions = [
            Product.status == "active",
            Product.category == category,
        ]

        # 如果最小值不为空
        if premium_min is not None:
            # WHERE status = 'active' AND category = '医疗' AND min_premium < x.xx
            conditions.append(Product.min_premium < premium_min)

        products = await self.session.scalars(
            select(Product)
            .where(*conditions)
            .order_by(
                Product.min_premium.asc().nullslast(),
                Product.id.asc(),
            )
            .limit(limit)
        )
        return products.all()