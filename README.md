# Capability Service (Minimal Backend)

一个最小独立后端服务，用于统一调用模型能力接口。

已实现接口：
- `POST /v1/capabilities/run`

已实现 capability：
- `text_summary`（必选）
- `word_count`（加分项）
- `text_summary` 支持 mock / DeepSeek 实际模型切换

## 目录结构

```text
test/
  app/
    capabilities.py
    main.py
    schemas.py
  tests/
    test_api.py
  .env.example
  requirements.txt
  README.md
```

## 启动方式

1. 创建并激活虚拟环境（可选但推荐）：

```bash
python3 -m venv .venv
source .venv/bin/activate
```

2. 安装依赖：

```bash
pip install -r requirements.txt
```

3. 配置环境变量（DeepSeek）：

```bash
cp .env.example .env
```

编辑 `.env` 并填写：
- `DEEPSEEK_API_KEY`：你的 key
- `DEEPSEEK_BASE_URL`：你自己的 DeepSeek base URL（按你的要求留空由你填写）
- `DEEPSEEK_MODEL`：默认 `deepseek-chat`
- `USE_REAL_MODEL`：`true` 使用 DeepSeek，`false` 使用本地 mock

4. 启动服务：

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

5. 健康检查：

```bash
curl http://127.0.0.1:8000/healthz
```

## 示例 curl 请求

### 1) `text_summary`

```bash
curl -X POST http://127.0.0.1:8000/v1/capabilities/run \
  -H "Content-Type: application/json" \
  -d '{
    "capability": "text_summary",
    "input": {
      "text": "华夏文明源远流长，自炎黄始，历经夏商周、秦汉唐宋明清，朝代更迭，文脉不绝，铸就辉煌历史篇章。",
      "max_length": 40
    },
    "request_id": "demo-req-001"
  }'
```

当 `.env` 中 `USE_REAL_MODEL=true` 时，`text_summary` 会真实调用 DeepSeek。

### 2) `word_count`（可选能力）

```bash
curl -X POST http://127.0.0.1:8000/v1/capabilities/run \
  -H "Content-Type: application/json" \
  -d '{
    "capability": "word_count",
    "input": {
      "text": "华夏文明源远流长，自炎黄始，历经夏商周、秦汉唐宋明清，朝代更迭，文脉不绝，铸就辉煌历史篇章。"
    }
  }'
```

## 运行测试

```bash
pytest -q
```

## 设计说明（production-ready 最小实践）

- 统一响应结构（成功/失败都包含 `meta`）
- 统一错误码（如 `INVALID_INPUT` / `CAPABILITY_NOT_FOUND` / `INTERNAL_ERROR`）
- 自动生成 `request_id`（调用方未传时）
- 记录基础日志（成功/失败/耗时）
- 能力注册表模式，便于扩展更多 capability
- `text_summary` 支持通过环境变量切换 mock/真实模型调用
