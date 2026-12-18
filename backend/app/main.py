from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.core.config import settings
from app.core.logging import configure_logging, get_logger
from app.modules.product.router import router as product_router
import uvicorn

# ============== 初始化日志系统 ==============
configure_logging(settings.logging.level)
logger = get_logger(__name__)

# ============== 数据库连接开启 ==============
# 生命周期管理（预留）
# 替代了已弃用的 @app.on_event
# 在FastApi应用启动时会执行一次 yield 之前的内容, 在应用关闭后会执行 yield 之后的内容
@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info(f"【{settings.app.name}】应用启动中...")
    from app.infra.database import check_database, close_database
    try:
        await check_database()
        yield
    finally:
        logger.info("应用关闭中... ")
        await close_database()

app = FastAPI(
    title=settings.app.name,
    debug=settings.app.debug,
    lifespan=lifespan,
)


# ============== 挂载路由到fastApi实例下 ==============
app.include_router(product_router)

@app.get("/health", summary="健康检测接口")
async def health_check() -> dict[str, str]:
    logger.info("执行健康检查")
    return {"status": "ok"}


if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host=settings.app.host,
        port=settings.app.port,
        reload=True
    )
