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

## MCP 调用流程

以用户问"北京天气怎么样"为例，完整调用链路如下：

```
用户        MCP 客户端 (Claude Desktop)      AI 模型 (Claude)       MCP 服务端 (本项目)
 │                 │                           │                       │
 │  "北京天气？"    │                           │                       │
 │────────────────►│                           │                       │
 │                 │  ① 启动时已完成工具发现      │                       │
 │                 │  (list_tools → get_weather)│                       │
 │                 │                           │                       │
 │                 │  ② 把用户消息 + 工具列表发给模型│                       │
 │                 │──────────────────────────►│                       │
 │                 │                           │                       │
 │                 │                 ③ AI 决定调用 get_weather          │
 │                 │                           │                       │
 │                 │  ④ 返回工具调用指令          │                       │
 │                 │◄──────────────────────────│                       │
 │                 │                           │                       │
 │                 │  ⑤ 通过 MCP 协议调用工具     │                       │
 │                 │───────────────────────────────────────────────────►│
 │                 │                           │              ⑥ 执行函数，查询数据
 │                 │  ⑦ 返回结果 "北京：晴，22°C"  │                       │
 │                 │◄───────────────────────────────────────────────────│
 │                 │                           │                       │
 │                 │  ⑧ 把工具结果再发给模型       │                       │
 │                 │──────────────────────────►│                       │
 │                 │                           │                       │
 │                 │                 ⑨ AI 基于结果生成自然语言回答        │
 │                 │                           │                       │
 │                 │  ⑩ 返回最终回答             │                       │
 │                 │◄──────────────────────────│                       │
 │                 │                           │                       │
 │  "北京今天晴，   │                           │                       │
 │   22°C..."     │                           │                       │
 │◄────────────────│                           │                       │
```

### 各阶段说明

| 步骤 | 阶段 | 说明 |
|------|------|------|
| ① | 工具发现 | 客户端启动时调用 `list_tools`，获取所有 `@mcp.tool()` 注册的函数名、描述、参数 schema |
| ② | 请求发送 | 客户端将用户消息和可用工具列表一起发给 AI 模型 |
| ③ | AI 决策 | 模型分析用户意图，决定是否需要调用工具、调用哪个工具、传什么参数 |
| ④⑤⑥ | 工具执行 | 客户端通过 JSON-RPC 调用 MCP 服务端的对应函数，服务端执行并返回结果 |
| ⑦⑧⑨ | 结果处理 | 客户端将工具返回值再次发给模型，模型结合结果生成自然语言回答 |
| ⑩ | 返回用户 | 最终回答展示给用户 |

### 关键点

- **AI 不直接调用 MCP 服务端**，中间由客户端做协议翻译
- **工具发现只做一次**（启动时），不是每次对话都重新获取
- **一次对话可能触发多次工具调用**，由 AI 自主决定

## MCP Tools vs Claude Code Skills 的区别

一个容易混淆的问题：MCP Tools 和 Claude Code Skills 都能扩展 AI 能力，但加载方式完全不同。

### MCP Tools — 启动时全量注入

所有 MCP server 的工具描述在启动时**全部**注入模型的上下文窗口：

```
System Prompt: "...你可以使用以下工具：
  - weather_server: get_weather(city), compare_weather(c1, c2)
  - db_server: query(sql), insert(table, data), delete(table, id)...
  - file_server: read(path), write(path, content), search(pattern)...
  - github_server: create_pr(), list_issues(), merge_pr()...
  ...（所有工具的完整描述始终占用上下文）
"
```

### Claude Code Skills — 用户触发时按需加载

Skill 只在用户输入 `/skill_name` 时才把内容注入上下文，不用就不占空间。

### 对比

| | MCP Tools | Claude Code Skills |
|---|---|---|
| 加载时机 | 启动时全量 | 用户触发时按需 |
| 上下文占用 | 始终占用 | 用时才占 |
| 触发方式 | AI 自主决定调用 | 用户主动 `/skill_name` |
| 适合场景 | 高频、通用能力 | 低频、专业工作流 |

### 实践建议

- MCP server 不宜装太多，工具数量要精简
- 过多的工具描述会吃掉上下文空间，反而降低回答质量
- 低频、重量级的工作流优先考虑用 Skill 而非 MCP Tool

## 项目结构

```
mcp_weather_example/
├── weather_server.py   # MCP 服务端（唯一核心文件）
├── pyproject.toml      # 项目配置
└── README.md
```
