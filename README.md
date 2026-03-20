# 任务队列管理系统 (Task Queue Management System)

提供异步任务投递、状态追踪、优先级调度、重试机制的RESTful API服务，适用于邮件发送、数据处理、定时任务等场景。

## 功能特性

- **异步任务投递**: 支持高并发任务提交
- **状态追踪**: 实时查看任务执行状态
- **优先级调度**: 支持LOW/NORMAL/HIGH/CRITICAL四级优先级
- **重试机制**: 指数退避重试策略
- **任务类型管理**: 可扩展的任务处理器系统
- **监控统计**: 实时仪表板和任务统计

## 项目结构

```
task_queue/
├── models/           # 数据模型层
│   ├── enums.py      # 枚举定义
│   ├── task.py       # 任务模型
│   ├── stats.py      # 统计模型
│   ├── requests.py   # 请求模型
│   └── responses.py  # 响应模型
├── exceptions/       # 异常体系
├── repository/       # 存储层
│   ├── base.py       # 抽象接口
│   ├── memory.py     # 内存实现
│   └── redis_repo.py # Redis实现
├── engine/           # 任务执行引擎
│   ├── handler.py    # 处理器接口
│   ├── executor.py   # 执行器
│   └── worker.py     # 工作进程
├── scheduler/        # 调度层
│   ├── retry_policy.py
│   └── scheduler.py
├── services/         # 服务层
│   ├── task_service.py
│   └── monitoring_service.py
├── api/              # API层
│   ├── task_controller.py
│   ├── task_type_controller.py
│   └── monitoring_controller.py
├── config/           # 配置
│   ├── settings.py
│   ├── container.py
│   └── event_bus.py
├── handlers/         # 示例处理器
│   ├── email_handler.py
│   ├── data_processing_handler.py
│   └── notification_handler.py
└── main.py           # 应用入口
```

## 安装依赖

```bash
pip install -r requirements.txt
```

## 运行方式

### 1. 同时运行API和Worker（推荐开发使用）

```bash
python run.py both
```

### 2. 仅运行API服务器

```bash
python run.py api
```

或

```bash
uvicorn task_queue.main:app --reload
```

### 3. 仅运行Worker

```bash
python run.py worker
```

### 4. 自定义参数

```bash
python run.py both --host 0.0.0.0 --port 8080 --log-level DEBUG
```

## API文档

启动服务后访问: http://localhost:8000/docs

### 主要接口

#### 任务管理
- `POST /api/v1/tasks` - 创建任务
- `GET /api/v1/tasks` - 列出任务
- `GET /api/v1/tasks/{task_id}` - 获取任务详情
- `GET /api/v1/tasks/{task_id}/progress` - 获取任务进度
- `POST /api/v1/tasks/{task_id}/cancel` - 取消任务
- `POST /api/v1/tasks/{task_id}/retry` - 重试任务
- `GET /api/v1/tasks/stats` - 获取任务统计

#### 任务类型
- `GET /api/v1/task-types` - 列出已注册的任务类型
- `GET /api/v1/task-types/{task_type}` - 获取处理器信息

#### 监控
- `GET /api/v1/monitoring/dashboard` - 获取仪表板统计
- `GET /api/v1/monitoring/health` - 健康检查
- `GET /api/v1/monitoring/slow-tasks` - 获取慢任务
- `GET /api/v1/monitoring/recent-failures` - 获取最近失败任务

## 使用示例

### 创建邮件任务

```bash
curl -X POST "http://localhost:8000/api/v1/tasks" \
  -H "Content-Type: application/json" \
  -d '{
    "task_type": "email",
    "payload": {
      "to": "user@example.com",
      "subject": "Welcome",
      "body": "Hello!"
    },
    "priority": "high"
  }'
```

### 创建数据处理任务

```bash
curl -X POST "http://localhost:8000/api/v1/tasks" \
  -H "Content-Type: application/json" \
  -d '{
    "task_type": "data_processing",
    "payload": {
      "data": [1, 2, 3, 4, 5],
      "operation": "sum"
    }
  }'
```

## 自定义任务处理器

继承 `TaskHandler` 类并实现必要方法：

```python
from task_queue.engine import TaskHandler

class MyHandler(TaskHandler):
    @property
    def task_type(self) -> str:
        return "my_task"

    async def execute(self, payload: dict) -> dict:
        # 执行业务逻辑
        return {"result": "success"}
```

然后在应用启动时注册：

```python
container.executor.register_handler(MyHandler())
```

## 配置

通过环境变量或 `.env` 文件配置：

```env
TASK_QUEUE_HOST=0.0.0.0
TASK_QUEUE_PORT=8000
TASK_QUEUE_LOG_LEVEL=INFO
TASK_QUEUE_REDIS_URL=redis://localhost:6379/0
TASK_QUEUE_DEFAULT_WORKER_COUNT=2
TASK_QUEUE_TASK_TIMEOUT_SECONDS=300
TASK_QUEUE_MAX_RETRY_ATTEMPTS=3
```

## 测试

运行API测试脚本：

```bash
python test_api.py
```

## 许可证

MIT License
