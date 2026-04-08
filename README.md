# MCP Weather Example

一个最简单的 MCP (Model Context Protocol) 示例项目，帮助理解 MCP 的核心概念。

## 什么是 MCP

MCP 是一个开放协议，让 AI 模型（如 Claude）能够通过标准化方式调用外部工具和数据源。

```
┌─────────────┐    MCP 协议    ┌─────────────┐
│  MCP 客户端  │ ◄──────────► │  MCP 服务端  │
│ (如 Claude)  │   JSON-RPC   │  本项目      │
└─────────────┘              └─────────────┘
```

## 三大核心概念

| 概念 | 说明 | 本例中 |
|------|------|--------|
| **Tool** | AI 可调用的函数 | 查天气、对比天气 |
| **Resource** | AI 可读取的只读数据 | 城市列表、天气概况 |
| **Prompt** | 预定义的提示词模板 | 天气播报模板 |

## 快速开始

```bash
# 安装依赖
uv venv && source .venv/bin/activate
uv pip install "mcp[cli]"

# 开发调试（打开交互式测试界面）
mcp dev weather_server.py

# 安装到 Claude Desktop
mcp install weather_server.py
```

## 项目结构

```
mcp_weather_example/
├── weather_server.py   # MCP 服务端（唯一核心文件）
├── pyproject.toml      # 项目配置
└── README.md
```
