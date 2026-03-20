#!/usr/bin/env python3
"""
API测试脚本
"""
import asyncio
import aiohttp
import json
from datetime import datetime

BASE_URL = "http://localhost:8001/api/v1"


async def test_create_task(session: aiohttp.ClientSession, task_type: str, payload: dict, priority: int = 2):
    """测试创建任务"""
    url = f"{BASE_URL}/tasks"
    data = {
        "task_type": task_type,
        "payload": payload,
        "priority": priority
    }

    async with session.post(url, json=data) as response:
        result = await response.json()
        print(f"Create task ({task_type}): {response.status}")
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return result.get("task_id")


async def test_get_task(session: aiohttp.ClientSession, task_id: str):
    """测试获取任务"""
    url = f"{BASE_URL}/tasks/{task_id}"

    async with session.get(url) as response:
        result = await response.json()
        print(f"Get task: {response.status}")
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return result


async def test_list_tasks(session: aiohttp.ClientSession):
    """测试列出任务"""
    url = f"{BASE_URL}/tasks"

    async with session.get(url) as response:
        result = await response.json()
        print(f"List tasks: {response.status}")
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return result


async def test_get_stats(session: aiohttp.ClientSession):
    """测试获取统计"""
    url = f"{BASE_URL}/tasks/stats"

    async with session.get(url) as response:
        result = await response.json()
        print(f"Get stats: {response.status}")
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return result


async def test_get_dashboard(session: aiohttp.ClientSession):
    """测试获取仪表板"""
    url = f"{BASE_URL}/monitoring/dashboard"

    async with session.get(url) as response:
        result = await response.json()
        print(f"Get dashboard: {response.status}")
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return result


async def test_get_health(session: aiohttp.ClientSession):
    """测试健康检查"""
    url = f"{BASE_URL}/monitoring/health"

    async with session.get(url) as response:
        result = await response.json()
        print(f"Health check: {response.status}")
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return result


async def test_list_task_types(session: aiohttp.ClientSession):
    """测试列出任务类型"""
    url = f"{BASE_URL}/task-types"

    async with session.get(url) as response:
        result = await response.json()
        print(f"List task types: {response.status}")
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return result


async def main():
    """主函数"""
    print("=" * 50)
    print("Task Queue Management System - API Test")
    print("=" * 50)
    print()

    async with aiohttp.ClientSession() as session:
        # 健康检查
        print("1. Health Check")
        print("-" * 30)
        await test_get_health(session)
        print()

        # 列出任务类型
        print("2. List Task Types")
        print("-" * 30)
        await test_list_task_types(session)
        print()

        # 创建邮件任务
        print("3. Create Email Task")
        print("-" * 30)
        email_task_id = await test_create_task(
            session,
            "email",
            {"to": "user@example.com", "subject": "Test Email", "body": "Hello!"},
            3  # HIGH priority
        )
        print()

        # 创建数据处理任务
        print("4. Create Data Processing Task")
        print("-" * 30)
        data_task_id = await test_create_task(
            session,
            "data_processing",
            {"data": [1, 2, 3, 4, 5], "operation": "sum"},
            2  # NORMAL priority
        )
        print()

        # 创建通知任务
        print("5. Create Notification Task")
        print("-" * 30)
        notif_task_id = await test_create_task(
            session,
            "notification",
            {"user_id": "123", "message": "Hello!", "channel": "push"},
            4  # CRITICAL priority
        )
        print()

        # 列出任务
        print("6. List Tasks")
        print("-" * 30)
        await test_list_tasks(session)
        print()

        # 获取统计
        print("7. Get Stats")
        print("-" * 30)
        await test_get_stats(session)
        print()

        # 获取仪表板
        print("8. Get Dashboard")
        print("-" * 30)
        await test_get_dashboard(session)
        print()

        # 等待任务执行
        print("9. Waiting for tasks to execute...")
        print("-" * 30)
        await asyncio.sleep(5)

        # 再次获取任务状态
        if email_task_id:
            print(f"10. Get Email Task Status ({email_task_id})")
            print("-" * 30)
            await test_get_task(session, email_task_id)
            print()

        # 最终统计
        print("11. Final Stats")
        print("-" * 30)
        await test_get_stats(session)
        print()

    print("=" * 50)
    print("Test completed!")
    print("=" * 50)


if __name__ == "__main__":
    asyncio.run(main())
