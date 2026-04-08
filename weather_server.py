"""
最简单的 MCP (Model Context Protocol) 服务端示例

MCP 核心概念：
  ┌─────────────┐    MCP协议    ┌─────────────┐
  │  MCP 客户端  │ ◄──────────► │  MCP 服务端  │
  │ (如 Claude)  │   JSON-RPC   │  (本文件)    │
  └─────────────┘              └─────────────┘

服务端提供三类能力：
  1. Tool（工具）  — 让 AI 能调用的函数，如查天气
  2. Resource（资源）— 让 AI 能读取的数据，如城市列表
  3. Prompt（提示词）— 预定义的提示模板

运行方式：
  pip install "mcp[cli]"
  mcp dev weather_server.py      # 开发调试
  mcp install weather_server.py  # 安装到 Claude Desktop
"""

from mcp.server.fastmcp import FastMCP

# ============================================================
# 第一步：创建 MCP 服务端实例
# 相当于一个"小服务器"，AI 通过它来访问你的功能
# ============================================================
mcp = FastMCP("weather-server")


# ============================================================
# 模拟数据：用字典代替真实数据库
# ============================================================
weather_db = {
    "北京": {"temp": 22, "condition": "晴", "humidity": 45},
    "上海": {"temp": 25, "condition": "多云", "humidity": 72},
    "广州": {"temp": 30, "condition": "雷阵雨", "humidity": 85},
    "深圳": {"temp": 28, "condition": "晴", "humidity": 68},
    "成都": {"temp": 18, "condition": "阴", "humidity": 60},
}


# ============================================================
# 第二步：定义 Tool（工具）
# Tool = AI 可以主动调用的函数
# 用 @mcp.tool() 装饰器注册，AI 会自动发现并使用
# ============================================================

@mcp.tool()
def get_weather(city: str) -> str:
    """查询指定城市的天气信息

    Args:
        city: 城市名称，如"北京"、"上海"
    """
    if city in weather_db:
        w = weather_db[city]
        return f"{city}：{w['condition']}，温度 {w['temp']}°C，湿度 {w['humidity']}%"
    return f"未找到城市「{city}」的天气数据"


@mcp.tool()
def compare_weather(city1: str, city2: str) -> str:
    """对比两个城市的天气差异

    Args:
        city1: 第一个城市
        city2: 第二个城市
    """
    if city1 not in weather_db:
        return f"未找到城市「{city1}」"
    if city2 not in weather_db:
        return f"未找到城市「{city2}」"

    w1, w2 = weather_db[city1], weather_db[city2]
    diff = w1["temp"] - w2["temp"]
    return (
        f"【{city1}】{w1['condition']} {w1['temp']}°C\n"
        f"【{city2}】{w2['condition']} {w2['temp']}°C\n"
        f"温差：{abs(diff)}°C（{'前者更热' if diff > 0 else '后者更热' if diff < 0 else '温度相同'}）"
    )


# ============================================================
# 第三步：定义 Resource（资源）
# Resource = AI 可以读取的数据源（只读）
# 用 @mcp.resource() 装饰器注册，通过 URI 访问
# ============================================================

@mcp.resource("weather://cities")
def list_cities() -> str:
    """返回所有支持查询天气的城市列表"""
    cities = "、".join(weather_db.keys())
    return f"支持查询的城市：{cities}"


@mcp.resource("weather://summary")
def weather_summary() -> str:
    """返回所有城市的天气概况"""
    lines = [f"  {city}：{w['condition']} {w['temp']}°C" for city, w in weather_db.items()]
    return "全国天气概况：\n" + "\n".join(lines)


# ============================================================
# 第四步：定义 Prompt（提示词模板）
# Prompt = 预定义的对话模板，用户可直接选用
# ============================================================

@mcp.prompt()
def weather_report(city: str) -> str:
    """生成天气播报提示词，让 AI 以播报员口吻汇报天气"""
    return f"请以天气播报员的口吻，播报{city}的天气情况。要求生动有趣，并给出穿衣建议。"


# ============================================================
# 启动服务
# ============================================================
if __name__ == "__main__":
    mcp.run()
