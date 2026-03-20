# 任务队列管理系统 (Task Queue Management System) 测试提示词

## 项目概述

这是一个基于 **FastAPI** 的异步任务队列管理系统，提供任务投递、状态追踪、优先级调度、重试机制等功能。

---

## 核心功能模块

### 1. 任务管理 API (`/api/v1/tasks`)

| 端点 | 方法 | 描述 |
|------|------|------|
| `/tasks` | POST | 创建任务 |
| `/tasks` | GET | 列出任务（支持分页、状态过滤、类型过滤） |
| `/tasks/{task_id}` | GET | 获取任务详情 |
| `/tasks/{task_id}/progress` | GET | 获取任务进度 |
| `/tasks/{task_id}/cancel` | POST | 取消任务 |
| `/tasks/{task_id}/retry` | POST | 重试任务 |
| `/tasks/stats` | GET | 获取任务统计 |

### 2. 任务类型 API (`/api/v1/task-types`)

| 端点 | 方法 | 描述 |
|------|------|------|
| `/task-types` | GET | 列出已注册的任务类型 |
| `/task-types/{task_type}` | GET | 获取处理器信息 |

### 3. 监控 API (`/api/v1/monitoring`)

| 端点 | 方法 | 描述 |
|------|------|------|
| `/monitoring/dashboard` | GET | 获取仪表板统计 |
| `/monitoring/health` | GET | 健康检查 |
| `/monitoring/slow-tasks` | GET | 获取慢任务（可配置阈值） |
| `/monitoring/recent-failures` | GET | 获取最近失败任务 |

---

## 数据模型

### 任务状态 (TaskStatus)

- `pending` - 待执行
- `running` - 执行中
- `success` - 成功
- `failed` - 失败
- `retrying` - 重试中
- `cancelled` - 已取消

### 任务优先级 (TaskPriority)

- `LOW` = 1
- `NORMAL` = 2
- `HIGH` = 3
- `CRITICAL` = 4

### 创建任务请求 (CreateTaskRequest)

```json
{
  "task_type": "string",
  "payload": {},
  "priority": "normal",
  "max_retries": 3,
  "delay_seconds": 0
}
```

### 任务响应 (TaskResponse)

```json
{
  "task_id": "uuid-string",
  "task_type": "string",
  "status": "pending|running|success|failed|retrying|cancelled",
  "priority": 1-4,
  "retry_count": 0,
  "max_retries": 3,
  "created_at": "ISO-8601",
  "scheduled_at": "ISO-8601",
  "started_at": "ISO-8601|null",
  "completed_at": "ISO-8601|null",
  "result": {}|null,
  "error_msg": "string|null"
}
```

---

## 内置任务处理器

1. **email** - 邮件发送任务
2. **data_processing** - 数据处理任务
3. **notification** - 通知任务

---

## 测试场景

### 场景 1: 基础任务生命周期

1. 创建不同类型的任务（email、data_processing、notification）
2. 验证任务创建响应包含 task_id
3. 查询任务详情，验证状态流转 (pending -> running -> success/failed)
4. 验证任务统计信息正确更新

### 场景 2: 优先级调度测试

1. 创建多个不同优先级的任务（LOW、NORMAL、HIGH、CRITICAL）
2. 验证高优先级任务优先执行
3. 检查任务列表排序是否符合优先级规则

### 场景 3: 分页与过滤

1. 创建多个任务
2. 测试分页参数 (limit, offset)
3. 测试状态过滤 (status=pending|running|success|failed)
4. 测试任务类型过滤 (task_type=email|data_processing|notification)
5. 验证 has_more 字段正确性

### 场景 4: 任务取消与重试

1. 创建一个长时间运行的任务
2. 在任务执行期间调用取消接口
3. 验证任务状态变为 cancelled
4. 对失败任务调用重试接口
5. 验证任务状态重置并重新执行

### 场景 5: 错误处理

1. 使用无效的任务类型创建任务 -> 期望 400 错误
2. 查询不存在的任务 ID -> 期望 404 错误
3. 使用无效的状态值过滤 -> 期望 400 错误
4. 验证错误响应格式符合标准

### 场景 6: 监控与统计

1. 获取仪表板统计数据
2. 验证健康检查端点返回正常
3. 获取慢任务列表（设置阈值）
4. 获取最近失败任务
5. 验证统计数据准确性

### 场景 7: FastAPI 特性验证

1. 访问 /docs 验证 Swagger UI 自动生成
2. 访问 /openapi.json 验证 OpenAPI 规范
3. 验证请求/响应模型验证（Pydantic）
4. 验证依赖注入系统（TaskService、MonitoringService）
5. 验证 CORS 中间件配置
6. 验证生命周期管理（lifespan）正确启动/停止 Worker

---

## 性能测试建议

1. 并发创建任务（测试异步处理能力）
2. 批量任务提交测试
3. 长轮询任务进度接口
4. 监控 API 响应时间

---

## 运行测试前的准备

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 启动服务（方式一：同时启动 API 和 Worker）
python run.py both

# 或方式二：分别启动
# 终端1: python run.py api
# 终端2: python run.py worker

# 3. 访问文档
open http://localhost:8000/docs
```

---

## 期望的测试输出

- 所有 API 端点返回正确的 HTTP 状态码
- 响应数据符合 Pydantic 模型定义
- 任务状态流转符合预期
- 统计数据的准确性
- FastAPI 自动生成的文档完整且准确
