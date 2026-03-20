import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from task_queue.config import AppConfig, init_container, get_container
from task_queue.api import create_api_router
from task_queue.handlers import register_handlers


def setup_logging(config: AppConfig):
    """设置日志"""
    logging.basicConfig(
        level=getattr(logging, config.log_level.upper()),
        format=config.log_format
    )


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时
    config = AppConfig()
    setup_logging(config)
    logger = logging.getLogger(__name__)

    logger.info(f"Starting {config.app_name} v{config.app_version}")

    # 初始化容器
    container = init_container(config)

    # 注册任务处理器
    register_handlers(container.executor)
    logger.info(f"Registered handlers: {container.executor.list_registered_types()}")

    # 启动Worker
    await container.worker.start()
    logger.info("Worker started")

    yield

    # 关闭时
    logger.info("Shutting down...")

    # 停止Worker
    await container.worker.stop(wait=True)
    logger.info("Worker stopped")


def create_app(config: AppConfig = None) -> FastAPI:
    """创建FastAPI应用"""
    config = config or AppConfig()

    app = FastAPI(
        title=config.app_name,
        version=config.app_version,
        description="异步任务投递、状态追踪、优先级调度、重试机制的RESTful API服务",
        lifespan=lifespan
    )

    # CORS中间件
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # 注册API路由
    api_router = create_api_router()
    app.include_router(api_router)

    @app.get("/")
    async def root():
        """根路径"""
        return {
            "name": config.app_name,
            "version": config.app_version,
            "docs_url": "/docs"
        }

    @app.get("/health")
    async def health():
        """健康检查端点"""
        container = get_container()
        health_status = await container.monitoring_service.get_health_check()
        return health_status

    return app


# 创建应用实例
app = create_app()

if __name__ == "__main__":
    import uvicorn

    config = AppConfig()
    uvicorn.run(
        "task_queue.main:app",
        host=config.host,
        port=config.port,
        reload=config.debug
    )
