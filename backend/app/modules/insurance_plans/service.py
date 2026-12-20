from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.insurance_plans.repository import InsurancePlanRepository
from app.modules.insurance_plans.schemas import InsurancePlanCreate


class InsurancePlanService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.repository = InsurancePlanRepository(session)

    async def create_plan(
        self,
        user_id: int,
        data: InsurancePlanCreate,
    ) -> UUID:
        try:
            plan = await self.repository.create(
                user_id=user_id,
                data=data,
            )
            # 提交事务
            await self.session.commit()
            return plan.id
        except Exception:
            # 出现异常回滚事务
            await self.session.rollback()
            raise