#!/usr/bin/env python3
"""
任务队列管理系统启动脚本
"""
import asyncio
import logging
import sys
from argparse import ArgumentParser

from task_queue.config import AppConfig, init_container
from task_queue.main import create_app


def setup_logging(level: str = "INFO"):
    """设置日志"""
    logging.basicConfig(
        level=getattr(logging, level.upper()),
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )


async def run_worker():
    """仅运行Worker模式"""
    config = AppConfig()
    setup_logging(config.log_level)
    logger = logging.getLogger(__name__)

    logger.info("Starting worker only mode...")

    container = init_container(config)

    # 注册示例处理器
    from task_queue.handlers import register_handlers
    register_handlers(container.executor)

    await container.worker.start()

    logger.info("Worker is running. Press Ctrl+C to stop.")

    try:
        while True:
            await asyncio.sleep(1)
    except KeyboardInterrupt:
        logger.info("Stopping worker...")
        await container.worker.stop()


def run_api():
    """运行API服务器模式"""
    import uvicorn

    config = AppConfig()
    setup_logging(config.log_level)

    print(f"Starting API server on {config.host}:{config.port}")
    print(f"API documentation: http://{config.host}:{config.port}/docs")

    uvicorn.run(
        "task_queue.main:app",
        host=config.host,
        port=config.port,
        reload=config.debug,
        log_level=config.log_level.lower()
    )


async def run_both():
    """同时运行API和Worker"""
    import uvicorn
    from multiprocessing import Process

    config = AppConfig()
    setup_logging(config.log_level)
    logger = logging.getLogger(__name__)

    # 启动Worker
    container = init_container(config)

    # 注册示例处理器
    from task_queue.handlers import register_handlers
    register_handlers(container.executor)

    await container.worker.start()
    logger.info("Worker started")

    # 启动API服务器
    config = uvicorn.Config(
        "task_queue.main:app",
        host=config.host,
        port=config.port,
        reload=config.debug,
        log_level=config.log_level.lower()
    )
    server = uvicorn.Server(config)

    logger.info(f"Starting API server on {config.host}:{config.port}")
    await server.serve()

    # 停止Worker
    await container.worker.stop()


def main():
    """主函数"""
    parser = ArgumentParser(description="Task Queue Management System")
    parser.add_argument(
        "mode",
        choices=["api", "worker", "both"],
        default="both",
        nargs="?",
        help="运行模式: api(仅API), worker(仅Worker), both(同时运行)"
    )
    parser.add_argument(
        "--host",
        default=None,
        help="API服务器主机地址"
    )
    parser.add_argument(
        "--port",
        type=int,
        default=None,
        help="API服务器端口"
    )
    parser.add_argument(
        "--log-level",
        default=None,
        choices=["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"],
        help="日志级别"
    )

    args = parser.parse_args()

    # 更新环境变量
    if args.host:
        import os
        os.environ["TASK_QUEUE_HOST"] = args.host
    if args.port:
        import os
        os.environ["TASK_QUEUE_PORT"] = str(args.port)
    if args.log_level:
        import os
        os.environ["TASK_QUEUE_LOG_LEVEL"] = args.log_level

    if args.mode == "worker":
        asyncio.run(run_worker())
    elif args.mode == "api":
        run_api()
    else:
        asyncio.run(run_both())


if __name__ == "__main__":
    main()
