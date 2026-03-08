# 设计文档 - 实时日志分析系统

## 概述

本系统是一个用于软件体系结构实验的实时日志分析系统，使用 Python 3.10+ 实现。系统将采用三种不同的架构风格（管道-过滤器、分层架构、事件驱动）来展示架构风格对系统质量属性的影响。

### 技术栈

- **后端语言**: Python 3.10+
- **Web 框架**: FastAPI（提供 REST API）
- **可视化前端**: Streamlit（纯 Python 可视化框架）
- **测试框架**: pytest（单元测试）+ hypothesis（属性测试）
- **架构图**: Mermaid（Markdown 中渲染）

### 技术栈选择理由

1. **Python 代码简洁**: 适合 150-300 行/架构的规模要求，语法清晰易读
2. **Streamlit 快速开发**: 用纯 Python 创建交互式 Web 界面，无需复杂前端开发
3. **FastAPI 高性能**: 提供异步 REST API，支持前后端分离，性能优异
4. **pytest + hypothesis 成熟**: Python 生态最成熟的测试工具，hypothesis 是业界标准的属性测试库
5. **快速开发**: 专注于架构设计对比，而非底层实现细节

### 核心设计目标

1. **架构风格对比**: 清晰展示三种架构风格的特征和差异
2. **质量属性度量**: 量化评估可扩展性、可维护性、性能、耦合度
3. **代码简洁性**: 每种架构实现控制在 150-300 行代码
4. **可视化展示**: 实时统计展示和架构图可视化
5. **完整测试**: 单元测试 + 属性测试覆盖核心功能

## 架构

### 整体架构

系统采用前后端分离架构：

```mermaid
graph TB
    subgraph "前端层"
        A[Streamlit 可视化界面]
        B[HTML/JS 备选界面]
    end
    
    subgraph "API 层"
        C[FastAPI REST API]
    end
    
    subgraph "业务逻辑层"
        D[管道-过滤器架构]
        E[分层架构]
        F[事件驱动架构]
    end
    
    subgraph "数据层"
        G[日志生成器]
        H[统计数据存储]
    end
    
    A -->|HTTP| C
    B -->|HTTP| C
    C --> D
    C --> E
    C --> F
    D --> G
    E --> G
    F --> G
    D --> H
    E --> H
    F --> H
```

### 三种架构风格实现

#### 1. 管道-过滤器架构 (Pipe-Filter)

```mermaid
graph LR
    A[日志生成器] -->|原始日志| B[解析过滤器]
    B -->|Log_Entry| C[级别过滤器]
    C -->|过滤后日志| D[统计过滤器]
    D -->|Statistics| E[输出过滤器]
```

**特征**:
- 数据流驱动，每个过滤器独立处理
- 使用 Python 生成器 (generator) 实现管道
- 过滤器可独立替换和组合

**核心组件**:
- `LogGenerator`: 生成模拟日志流
- `ParserFilter`: 解析原始日志为结构化对象
- `LevelFilter`: 按级别过滤日志
- `AggregatorFilter`: 统计日志数量
- `OutputFilter`: 格式化输出结果

#### 2. 分层架构 (Layered)

```mermaid
graph TB
    subgraph "表示层 (Presentation Layer)"
        A1[输入处理]
        A2[输出格式化]
    end
    
    subgraph "业务逻辑层 (Business Logic Layer)"
        B1[日志解析器]
        B2[日志过滤器]
        B3[统计聚合器]
    end
    
    subgraph "数据访问层 (Data Access Layer)"
        C1[日志数据管理]
        C2[统计数据存储]
    end
    
    A1 --> B1
    A2 --> B3
    B1 --> C1
    B2 --> C1
    B3 --> C2
```

**特征**:
- 层次分离，单向依赖
- 上层只能调用相邻下层接口
- 关注点分离，职责清晰

**核心组件**:
- **表示层**: `InputHandler`, `OutputFormatter`
- **业务逻辑层**: `LogParser`, `LogFilter`, `StatisticsAggregator`
- **数据访问层**: `LogRepository`, `StatisticsStore`

#### 3. 事件驱动架构 (Event-Driven)

```mermaid
graph TB
    A[日志生成器] -->|LogReceivedEvent| B[事件总线]
    B --> C[解析器组件]
    C -->|LogParsedEvent| B
    B --> D[过滤器组件]
    D -->|LogFilteredEvent| B
    B --> E[统计器组件]
    E -->|StatisticsUpdatedEvent| B
    B --> F[输出组件]
```

**特征**:
- 松耦合，组件通过事件通信
- 异步处理，支持并发
- 动态订阅，易于扩展

**核心组件**:
- `EventBus`: 事件总线（使用 Python `queue.Queue`）
- `LogReceiver`: 接收日志并发布事件
- `LogParserComponent`: 订阅日志接收事件，发布解析事件
- `LogFilterComponent`: 订阅解析事件，发布过滤事件
- `StatisticsComponent`: 订阅过滤事件，发布统计事件
- `OutputComponent`: 订阅统计事件，输出结果

### 项目结构

```
real-time-log-analysis/
├── src/
│   ├── common/                    # 共享代码
│   │   ├── __init__.py
│   │   ├── models.py             # 数据模型 (LogEntry, Statistics)
│   │   ├── parser.py             # 日志解析器
│   │   ├── generator.py          # 日志生成器
│   │   └── config.py             # 配置管理
│   ├── pipe_filter/              # 管道-过滤器架构
│   │   ├── __init__.py
│   │   ├── filters.py            # 各种过滤器
│   │   └── pipeline.py           # 管道组装
│   ├── layered/                  # 分层架构
│   │   ├── __init__.py
│   │   ├── presentation.py       # 表示层
│   │   ├── business.py           # 业务逻辑层
│   │   └── data.py               # 数据访问层
│   ├── event_driven/             # 事件驱动架构
│   │   ├── __init__.py
│   │   ├── event_bus.py          # 事件总线
│   │   ├── events.py             # 事件定义
│   │   └── components.py         # 各组件
│   ├── api/                      # FastAPI REST API
│   │   ├── __init__.py
│   │   ├── main.py               # API 入口
│   │   └── routes.py             # API 路由
│   ├── ui/                       # Streamlit 界面
│   │   └── dashboard.py          # 可视化仪表板
│   └── metrics/                  # 质量属性度量
│       ├── __init__.py
│       └── collector.py          # 度量收集器
├── tests/                        # 测试代码
│   ├── test_common.py
│   ├── test_pipe_filter.py
│   ├── test_layered.py
│   ├── test_event_driven.py
│   └── property_tests.py         # 属性测试
├── docs/                         # 文档
│   ├── architecture_diagrams.md  # 架构图
│   ├── quality_analysis.md       # 质量属性分析
│   └── architecture_decisions.md # 架构决策记录
├── config/                       # 配置文件
│   └── default_config.yaml
├── requirements.txt              # 依赖包
├── README.md
└── main.py                       # 主入口
```

## 组件和接口

### 核心数据模型

```python
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Optional

class LogLevel(Enum):
    """日志级别枚举"""
    INFO = "INFO"
    WARN = "WARN"
    ERROR = "ERROR"

@dataclass
class LogEntry:
    """日志条目"""
    timestamp: datetime
    level: LogLevel
    message: str
    
    def __str__(self) -> str:
        """格式化为标准日志文本"""
        return f"[{self.timestamp.isoformat()}] {self.level.value}: {self.message}"

@dataclass
class Statistics:
    """统计数据"""
    info_count: int = 0
    warn_count: int = 0
    error_count: int = 0
    total_count: int = 0
    throughput: float = 0.0  # 条/秒
    
    def to_dict(self) -> dict:
        """转换为字典"""
        return {
            "info": self.info_count,
            "warn": self.warn_count,
            "error": self.error_count,
            "total": self.total_count,
            "throughput": self.throughput
        }

@dataclass
class Configuration:
    """系统配置"""
    log_rate: int = 100  # 每秒生成日志数
    info_ratio: float = 0.7
    warn_ratio: float = 0.2
    error_ratio: float = 0.1
    filter_levels: list[LogLevel] = None
    output_format: str = "json"  # json 或 text
    
    def __post_init__(self):
        if self.filter_levels is None:
            self.filter_levels = list(LogLevel)
```

### 共享组件接口

#### 日志解析器

```python
class LogParser:
    """日志解析器 - 解析原始日志文本为 LogEntry 对象"""
    
    @staticmethod
    def parse(log_text: str) -> LogEntry:
        """
        解析日志文本
        
        Args:
            log_text: 原始日志文本，格式: [timestamp] LEVEL: message
            
        Returns:
            LogEntry 对象
            
        Raises:
            ValueError: 日志格式不正确
        """
        pass
    
    @staticmethod
    def format(log_entry: LogEntry) -> str:
        """
        格式化 LogEntry 为文本
        
        Args:
            log_entry: 日志条目对象
            
        Returns:
            格式化的日志文本
        """
        pass
```

#### 日志生成器

```python
class LogGenerator:
    """日志生成器 - 生成模拟日志流"""
    
    def __init__(self, config: Configuration):
        self.config = config
    
    def generate(self, count: int) -> Iterator[LogEntry]:
        """
        生成指定数量的日志
        
        Args:
            count: 生成日志数量
            
        Yields:
            LogEntry 对象
        """
        pass
```

### FastAPI REST API 设计

```python
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="实时日志分析系统 API")

class ArchitectureType(str, Enum):
    PIPE_FILTER = "pipe_filter"
    LAYERED = "layered"
    EVENT_DRIVEN = "event_driven"

class StartRequest(BaseModel):
    """启动请求"""
    architecture: ArchitectureType
    config: dict

class StatisticsResponse(BaseModel):
    """统计响应"""
    info: int
    warn: int
    error: int
    total: int
    throughput: float

# API 端点
@app.post("/api/start")
async def start_analysis(request: StartRequest):
    """启动日志分析"""
    pass

@app.get("/api/statistics/{architecture}")
async def get_statistics(architecture: ArchitectureType) -> StatisticsResponse:
    """获取实时统计"""
    pass

@app.post("/api/stop/{architecture}")
async def stop_analysis(architecture: ArchitectureType):
    """停止日志分析"""
    pass

@app.get("/api/metrics")
async def get_metrics():
    """获取质量属性度量"""
    pass
```

### Streamlit 界面设计

```python
import streamlit as st
import requests
import time

def main():
    st.title("实时日志分析系统")
    
    # 架构选择
    architecture = st.selectbox(
        "选择架构风格",
        ["pipe_filter", "layered", "event_driven"],
        format_func=lambda x: {
            "pipe_filter": "管道-过滤器架构",
            "layered": "分层架构",
            "event_driven": "事件驱动架构"
        }[x]
    )
    
    # 配置参数
    with st.sidebar:
        st.header("配置参数")
        log_rate = st.slider("日志生成速率 (条/秒)", 10, 1000, 100)
        info_ratio = st.slider("INFO 比例", 0.0, 1.0, 0.7)
        warn_ratio = st.slider("WARN 比例", 0.0, 1.0, 0.2)
        error_ratio = st.slider("ERROR 比例", 0.0, 1.0, 0.1)
    
    # 控制按钮
    col1, col2 = st.columns(2)
    with col1:
        if st.button("启动分析"):
            # 调用 API 启动
            pass
    with col2:
        if st.button("停止分析"):
            # 调用 API 停止
            pass
    
    # 实时统计展示
    st.header("实时统计")
    placeholder = st.empty()
    
    # 定时刷新统计数据
    while True:
        # 从 API 获取统计数据
        stats = get_statistics_from_api(architecture)
        
        with placeholder.container():
            col1, col2, col3, col4 = st.columns(4)
            col1.metric("INFO", stats["info"])
            col2.metric("WARN", stats["warn"])
            col3.metric("ERROR", stats["error"])
            col4.metric("吞吐量", f"{stats['throughput']:.1f} 条/秒")
            
            # 图表展示
            st.bar_chart({
                "INFO": stats["info"],
                "WARN": stats["warn"],
                "ERROR": stats["error"]
            })
        
        time.sleep(1)
```

## 数据模型

### 日志条目 (LogEntry)

- `timestamp`: datetime - 日志时间戳
- `level`: LogLevel - 日志级别 (INFO/WARN/ERROR)
- `message`: str - 日志消息内容

### 统计数据 (Statistics)

- `info_count`: int - INFO 级别日志数量
- `warn_count`: int - WARN 级别日志数量
- `error_count`: int - ERROR 级别日志数量
- `total_count`: int - 总日志数量
- `throughput`: float - 吞吐量（条/秒）

### 配置对象 (Configuration)

- `log_rate`: int - 日志生成速率
- `info_ratio`: float - INFO 级别比例
- `warn_ratio`: float - WARN 级别比例
- `error_ratio`: float - ERROR 级别比例
- `filter_levels`: list[LogLevel] - 过滤级别列表
- `output_format`: str - 输出格式 (json/text)

### 事件类型 (Event-Driven 架构)

```python
from dataclasses import dataclass
from typing import Any

@dataclass
class Event:
    """基础事件类"""
    event_type: str
    data: Any
    timestamp: datetime

class EventType(Enum):
    """事件类型枚举"""
    LOG_RECEIVED = "log_received"
    LOG_PARSED = "log_parsed"
    LOG_FILTERED = "log_filtered"
    STATISTICS_UPDATED = "statistics_updated"
```



## 正确性属性

*属性是指在系统所有有效执行中都应该成立的特征或行为——本质上是关于系统应该做什么的形式化陈述。属性是人类可读规范和机器可验证正确性保证之间的桥梁。*

### 属性反思

在分析验收标准后，我识别出以下可测试属性。经过反思，我将一些逻辑上冗余或可合并的属性进行了整合：

- 需求 2.1 和 2.2 可以合并：解析功能本身就包含了提取所有字段
- 需求 6.1、6.2、6.3 可以合并为一个通用的过滤属性：对于任意级别集合的过滤
- 需求 12.2 和 12.4 可以合并：错误记录是同一功能

### 属性 1: 日志生成包含所有级别

*对于任意* 足够大的日志批次（如 100 条以上），生成的日志应该包含 INFO、WARN、ERROR 所有三种级别。

**验证: 需求 1.1**

### 属性 2: 生成的日志包含完整字段

*对于任意* 生成的日志条目，它应该包含非空的时间戳、级别和消息内容三个字段。

**验证: 需求 1.2**

### 属性 3: 日志级别分布符合配置

*对于任意* 配置的级别分布比例，生成足够大批次的日志后，实际各级别的比例应该接近配置值（允许合理的统计误差，如 ±5%）。

**验证: 需求 1.4**

### 属性 4: 日志解析往返属性

*对于任意* 有效的 LogEntry 对象，将其格式化为文本后再解析，应该产生等价的对象（时间戳、级别、消息内容都相同）。

**验证: 需求 2.5**

### 属性 5: 解析错误的日志返回错误信息

*对于任意* 格式不正确的日志文本（如缺少时间戳、级别格式错误、缺少冒号分隔符等），解析器应该抛出异常或返回错误，而不是返回不正确的 LogEntry 对象。

**验证: 需求 2.3**

### 属性 6: 格式化输出符合标准格式

*对于任意* LogEntry 对象，格式化后的文本应该符合标准格式：`[timestamp] LEVEL: message`，其中 timestamp 为 ISO 格式。

**验证: 需求 2.4**

### 属性 7: 级别过滤正确性

*对于任意* 日志流和任意级别过滤集合，过滤后的输出应该只包含指定级别的日志，且不丢失任何匹配的日志。

**验证: 需求 6.1, 6.2, 6.3**

### 属性 8: 空过滤器传递所有日志

*对于任意* 日志流，当过滤级别集合为空或包含所有级别时，过滤器应该传递所有输入日志。

**验证: 需求 6.5**

### 属性 9: 统计计数正确性

*对于任意* 已知组成的日志流（如 10 条 INFO、5 条 WARN、3 条 ERROR），统计器应该输出正确的各级别计数（info_count=10, warn_count=5, error_count=3, total_count=18）。

**验证: 需求 7.1**

### 属性 10: 统计重置功能

*对于任意* 非零的统计状态，调用重置后，所有计数器应该归零。

**验证: 需求 7.3**

### 属性 11: 并发统计的线程安全性

*对于任意* 日志流，当多个线程并发更新统计时，最终的总计数应该等于所有线程处理的日志总数（无丢失、无重复计数）。

**验证: 需求 7.5**

### 属性 12: 事件总线分发给所有订阅者

*对于任意* 事件和任意数量的订阅者，当事件发布到事件总线时，所有订阅该事件类型的订阅者都应该收到该事件。

**验证: 需求 5.3**

### 属性 13: 动态订阅者管理

*对于任意* 事件总线状态，动态添加订阅者后，该订阅者应该能收到后续事件；移除订阅者后，该订阅者不应再收到事件。

**验证: 需求 5.5**

### 属性 14: 配置解析往返属性

*对于任意* 有效的 Configuration 对象，将其序列化为配置文件后再解析，应该产生等价的配置对象（所有参数值相同）。

**验证: 需求 10.4**

### 属性 15: 无效配置返回错误

*对于任意* 格式不正确或参数值非法的配置文件（如负数的日志速率、比例之和不为 1），解析器应该返回描述性错误信息。

**验证: 需求 10.2**

### 属性 16: 错误日志不中断处理流程

*对于任意* 包含格式错误日志的日志流，系统应该记录错误并继续处理后续的有效日志，不应该因为单条错误日志而停止整个处理流程。

**验证: 需求 12.1**

### 属性 17: 错误记录完整性

*对于任意* 处理失败的日志，系统应该在错误日志中记录失败的日志内容和错误详情。

**验证: 需求 12.2, 12.4**

### 属性 18: 高错误率触发警告

*对于任意* 日志流，当错误日志比例超过 5% 时，系统应该发出警告。

**验证: 需求 12.5**

## 错误处理

### 解析错误

- **格式错误**: 日志文本不符合 `[timestamp] LEVEL: message` 格式
  - 处理: 抛出 `ValueError`，包含错误描述和行号
  - 恢复: 记录错误，继续处理下一条日志

- **时间戳解析错误**: 时间戳格式不正确
  - 处理: 抛出 `ValueError`，说明时间戳格式要求
  - 恢复: 使用当前时间作为默认值（可选）

- **未知日志级别**: 级别不是 INFO/WARN/ERROR
  - 处理: 抛出 `ValueError`，列出有效级别
  - 恢复: 默认为 INFO 级别（可选）

### 配置错误

- **配置文件不存在**: 启动时找不到配置文件
  - 处理: 使用默认配置值
  - 日志: 记录警告信息

- **配置参数非法**: 如负数速率、比例之和不为 1
  - 处理: 抛出 `ValueError`，说明参数约束
  - 恢复: 使用默认值或拒绝启动

### 运行时错误

- **组件崩溃**: 某个处理组件抛出异常
  - 处理: 捕获异常，记录错误详情
  - 恢复: 尝试重启组件，恢复处理

- **内存不足**: 日志积压导致内存耗尽
  - 处理: 限制队列大小，丢弃最旧的日志
  - 日志: 记录丢弃日志数量

- **高错误率**: 错误日志超过 5%
  - 处理: 发出警告，但继续运行
  - 日志: 记录错误率统计

### 错误日志格式

```python
{
    "timestamp": "2024-01-15T10:30:45.123456",
    "error_type": "ParseError",
    "message": "Invalid log format: missing timestamp",
    "failed_log": "[原始日志内容]",
    "line_number": 42
}
```

## 测试策略

### 双重测试方法

本系统采用单元测试和属性测试相结合的方法，确保全面的测试覆盖：

- **单元测试**: 验证特定示例、边界情况和错误条件
- **属性测试**: 验证跨所有输入的通用属性
- 两者互补：单元测试捕获具体错误，属性测试验证通用正确性

### 单元测试策略

使用 pytest 框架，重点测试：

1. **具体示例**:
   - 解析标准格式日志
   - 过滤特定级别
   - 统计已知日志集合

2. **边界情况**:
   - 空日志流
   - 单条日志
   - 极大日志流（性能测试）

3. **错误条件**:
   - 格式错误的日志
   - 无效配置
   - 组件故障

4. **集成测试**:
   - 端到端日志处理流程
   - 多架构对比测试
   - API 端点测试

### 属性测试策略

使用 hypothesis 框架，配置要求：

- **最小迭代次数**: 每个属性测试运行 100 次迭代
- **标签格式**: 每个测试必须引用设计文档中的属性
  - 格式: `# Feature: real-time-log-analysis-system, Property {number}: {property_text}`

**属性测试示例**:

```python
from hypothesis import given, strategies as st
import pytest

# Feature: real-time-log-analysis-system, Property 4: 日志解析往返属性
@given(
    timestamp=st.datetimes(),
    level=st.sampled_from([LogLevel.INFO, LogLevel.WARN, LogLevel.ERROR]),
    message=st.text(min_size=1)
)
@pytest.mark.property_test
def test_log_entry_roundtrip(timestamp, level, message):
    """
    对于任意有效的 LogEntry 对象，格式化后再解析应该产生等价对象
    """
    original = LogEntry(timestamp=timestamp, level=level, message=message)
    formatted = LogParser.format(original)
    parsed = LogParser.parse(formatted)
    
    assert parsed.timestamp == original.timestamp
    assert parsed.level == original.level
    assert parsed.message == original.message

# Feature: real-time-log-analysis-system, Property 7: 级别过滤正确性
@given(
    logs=st.lists(
        st.builds(
            LogEntry,
            timestamp=st.datetimes(),
            level=st.sampled_from([LogLevel.INFO, LogLevel.WARN, LogLevel.ERROR]),
            message=st.text(min_size=1)
        ),
        min_size=0,
        max_size=100
    ),
    filter_levels=st.sets(st.sampled_from([LogLevel.INFO, LogLevel.WARN, LogLevel.ERROR]))
)
@pytest.mark.property_test
def test_level_filter_correctness(logs, filter_levels):
    """
    对于任意日志流和级别过滤集合，过滤后只包含指定级别的日志
    """
    filtered = list(apply_level_filter(logs, filter_levels))
    
    # 所有输出日志的级别都在过滤集合中
    assert all(log.level in filter_levels for log in filtered)
    
    # 所有匹配的输入日志都在输出中
    expected = [log for log in logs if log.level in filter_levels]
    assert len(filtered) == len(expected)

# Feature: real-time-log-analysis-system, Property 9: 统计计数正确性
@given(
    info_count=st.integers(min_value=0, max_value=100),
    warn_count=st.integers(min_value=0, max_value=100),
    error_count=st.integers(min_value=0, max_value=100)
)
@pytest.mark.property_test
def test_statistics_counting(info_count, warn_count, error_count):
    """
    对于任意已知组成的日志流，统计器应该输出正确的计数
    """
    logs = (
        [LogEntry(datetime.now(), LogLevel.INFO, "test")] * info_count +
        [LogEntry(datetime.now(), LogLevel.WARN, "test")] * warn_count +
        [LogEntry(datetime.now(), LogLevel.ERROR, "test")] * error_count
    )
    
    stats = compute_statistics(logs)
    
    assert stats.info_count == info_count
    assert stats.warn_count == warn_count
    assert stats.error_count == error_count
    assert stats.total_count == info_count + warn_count + error_count
```

### 测试组织

```
tests/
├── unit/
│   ├── test_parser.py           # 解析器单元测试
│   ├── test_generator.py        # 生成器单元测试
│   ├── test_filter.py           # 过滤器单元测试
│   └── test_aggregator.py       # 聚合器单元测试
├── integration/
│   ├── test_pipe_filter.py      # 管道-过滤器集成测试
│   ├── test_layered.py          # 分层架构集成测试
│   └── test_event_driven.py     # 事件驱动集成测试
├── property/
│   ├── test_parsing_properties.py      # 解析相关属性测试
│   ├── test_filtering_properties.py    # 过滤相关属性测试
│   ├── test_statistics_properties.py   # 统计相关属性测试
│   └── test_config_properties.py       # 配置相关属性测试
├── performance/
│   └── test_benchmarks.py       # 性能基准测试
└── conftest.py                  # pytest 配置和 fixtures
```

### 测试覆盖目标

- **代码覆盖率**: 至少 80%
- **属性测试覆盖**: 所有设计文档中的属性都有对应的属性测试
- **架构覆盖**: 每种架构都有独立的测试套件
- **错误场景覆盖**: 所有错误处理路径都有测试

### 持续集成

- 每次提交自动运行所有测试
- 属性测试配置为 100 次迭代
- 性能测试在专用环境中运行
- 测试失败阻止合并

## 依赖包列表

```txt
# requirements.txt

# Web 框架
fastapi==0.104.1
uvicorn[standard]==0.24.0
pydantic==2.5.0

# 可视化
streamlit==1.28.0
plotly==5.18.0

# 测试
pytest==7.4.3
pytest-cov==4.1.0
pytest-asyncio==0.21.1
hypothesis==6.92.1

# 配置管理
pyyaml==6.0.1
python-dotenv==1.0.0

# 工具
python-dateutil==2.8.2
```

## 实现细节

### Python 特定实现

#### 1. 使用生成器实现管道

```python
from typing import Iterator, Callable

def pipeline(*filters: Callable[[Iterator], Iterator]) -> Callable:
    """
    组合多个过滤器为管道
    
    Args:
        *filters: 过滤器函数，每个接受迭代器返回迭代器
        
    Returns:
        组合后的管道函数
    """
    def composed(source: Iterator) -> Iterator:
        result = source
        for filter_func in filters:
            result = filter_func(result)
        return result
    return composed

# 使用示例
def parse_filter(logs: Iterator[str]) -> Iterator[LogEntry]:
    for log_text in logs:
        try:
            yield LogParser.parse(log_text)
        except ValueError:
            continue  # 跳过错误日志

def level_filter(levels: set[LogLevel]):
    def filter_func(logs: Iterator[LogEntry]) -> Iterator[LogEntry]:
        for log in logs:
            if log.level in levels:
                yield log
    return filter_func

# 组装管道
pipe = pipeline(
    parse_filter,
    level_filter({LogLevel.ERROR}),
    aggregate_filter
)
```

#### 2. 使用 queue.Queue 实现事件总线

```python
from queue import Queue
from threading import Thread
from typing import Callable, Dict, List

class EventBus:
    """事件总线实现"""
    
    def __init__(self):
        self.queue = Queue()
        self.subscribers: Dict[str, List[Callable]] = {}
        self.running = False
        self.worker_thread = None
    
    def subscribe(self, event_type: str, handler: Callable):
        """订阅事件"""
        if event_type not in self.subscribers:
            self.subscribers[event_type] = []
        self.subscribers[event_type].append(handler)
    
    def unsubscribe(self, event_type: str, handler: Callable):
        """取消订阅"""
        if event_type in self.subscribers:
            self.subscribers[event_type].remove(handler)
    
    def publish(self, event: Event):
        """发布事件"""
        self.queue.put(event)
    
    def start(self):
        """启动事件处理"""
        self.running = True
        self.worker_thread = Thread(target=self._process_events)
        self.worker_thread.start()
    
    def stop(self):
        """停止事件处理"""
        self.running = False
        if self.worker_thread:
            self.worker_thread.join()
    
    def _process_events(self):
        """处理事件队列"""
        while self.running:
            try:
                event = self.queue.get(timeout=0.1)
                handlers = self.subscribers.get(event.event_type, [])
                for handler in handlers:
                    try:
                        handler(event)
                    except Exception as e:
                        print(f"Handler error: {e}")
            except:
                continue
```

#### 3. 使用 dataclass 和 Enum

```python
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime

class LogLevel(Enum):
    INFO = "INFO"
    WARN = "WARN"
    ERROR = "ERROR"

@dataclass
class LogEntry:
    timestamp: datetime
    level: LogLevel
    message: str
    
    def __str__(self) -> str:
        return f"[{self.timestamp.isoformat()}] {self.level.value}: {self.message}"

@dataclass
class Statistics:
    info_count: int = 0
    warn_count: int = 0
    error_count: int = 0
    
    @property
    def total_count(self) -> int:
        return self.info_count + self.warn_count + self.error_count
```

#### 4. FastAPI 异步实现

```python
from fastapi import FastAPI, BackgroundTasks
from typing import Dict
import asyncio

app = FastAPI()

# 全局状态管理
analyzers: Dict[str, Any] = {}

@app.post("/api/start")
async def start_analysis(
    request: StartRequest,
    background_tasks: BackgroundTasks
):
    """启动日志分析（后台任务）"""
    analyzer = create_analyzer(request.architecture, request.config)
    analyzers[request.architecture] = analyzer
    
    # 在后台运行分析
    background_tasks.add_task(analyzer.run)
    
    return {"status": "started", "architecture": request.architecture}

@app.get("/api/statistics/{architecture}")
async def get_statistics(architecture: str) -> StatisticsResponse:
    """获取实时统计（异步）"""
    if architecture not in analyzers:
        raise HTTPException(status_code=404, detail="Analyzer not found")
    
    stats = await analyzers[architecture].get_statistics()
    return StatisticsResponse(**stats.to_dict())
```

### 架构质量属性度量实现

```python
from dataclasses import dataclass
from typing import Dict, Any

@dataclass
class QualityMetrics:
    """质量属性度量"""
    architecture_name: str
    
    # 可扩展性指标
    component_count: int
    lines_of_code: int
    coupling_score: float  # 0-1, 越低越好
    
    # 可维护性指标
    cohesion_score: float  # 0-1, 越高越好
    complexity_score: float  # 圈复杂度平均值
    
    # 性能指标
    throughput: float  # 条/秒
    latency_avg: float  # 毫秒
    latency_p99: float  # 毫秒
    memory_usage: float  # MB
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "architecture": self.architecture_name,
            "extensibility": {
                "components": self.component_count,
                "loc": self.lines_of_code,
                "coupling": self.coupling_score
            },
            "maintainability": {
                "cohesion": self.cohesion_score,
                "complexity": self.complexity_score
            },
            "performance": {
                "throughput": self.throughput,
                "latency_avg": self.latency_avg,
                "latency_p99": self.latency_p99,
                "memory_mb": self.memory_usage
            }
        }

class MetricsCollector:
    """度量收集器"""
    
    def collect_metrics(self, architecture_name: str) -> QualityMetrics:
        """收集指定架构的质量度量"""
        # 实现度量收集逻辑
        pass
    
    def compare_architectures(self) -> Dict[str, QualityMetrics]:
        """比较所有架构的质量度量"""
        return {
            "pipe_filter": self.collect_metrics("pipe_filter"),
            "layered": self.collect_metrics("layered"),
            "event_driven": self.collect_metrics("event_driven")
        }
```

## 架构决策记录

### ADR-001: 选择 Python 作为实现语言

**状态**: 已接受

**背景**: 需要选择合适的编程语言实现三种架构风格

**决策**: 使用 Python 3.10+

**理由**:
- 代码简洁，适合 150-300 行/架构的规模要求
- 丰富的生态系统（FastAPI, Streamlit, pytest, hypothesis）
- 生成器和装饰器等特性适合实现管道-过滤器模式
- 动态类型便于快速原型开发

**后果**:
- 正面: 开发速度快，代码可读性高
- 负面: 性能可能不如编译型语言，但对实验系统足够

### ADR-002: 选择 FastAPI 而非 Flask

**状态**: 已接受

**背景**: 需要提供 REST API 支持前后端分离

**决策**: 使用 FastAPI

**理由**:
- 原生支持异步，性能更好
- 自动生成 API 文档（OpenAPI/Swagger）
- 类型提示和数据验证（Pydantic）
- 现代化设计，更适合新项目

**后果**:
- 正面: 高性能，类型安全，文档自动化
- 负面: 学习曲线略高于 Flask

### ADR-003: 使用 Streamlit 作为可视化前端

**状态**: 已接受

**背景**: 需要实时展示统计数据和架构对比

**决策**: 使用 Streamlit

**理由**:
- 纯 Python 实现，无需前端开发
- 内置实时刷新和交互组件
- 快速开发，专注于数据展示
- 适合实验和演示场景

**后果**:
- 正面: 开发效率极高，代码量少
- 负面: 定制化能力有限，不适合复杂 UI

### ADR-004: 使用 hypothesis 进行属性测试

**状态**: 已接受

**背景**: 需要验证系统的通用正确性属性

**决策**: 使用 hypothesis 框架

**理由**:
- Python 生态最成熟的属性测试库
- 智能的测试用例生成和缩减
- 与 pytest 无缝集成
- 业界标准，文档完善

**后果**:
- 正面: 高质量的属性测试，自动发现边界情况
- 负面: 测试运行时间较长（100+ 迭代）

### ADR-005: 三种架构独立目录结构

**状态**: 已接受

**背景**: 需要清晰展示三种架构的差异

**决策**: 使用独立目录（pipe_filter/, layered/, event_driven/）

**理由**:
- 清晰的架构边界
- 便于独立运行和测试
- 易于对比代码结构
- 符合实验教学目标

**后果**:
- 正面: 架构差异一目了然，易于理解
- 负面: 可能有少量代码重复（通过 common/ 缓解）

## 总结

本设计文档定义了基于 Python 技术栈的实时日志分析系统，采用三种架构风格（管道-过滤器、分层、事件驱动）实现相同功能，以展示架构风格对系统质量属性的影响。

关键设计要点：
1. 使用 FastAPI 提供高性能 REST API
2. 使用 Streamlit 实现纯 Python 可视化界面
3. 使用 pytest + hypothesis 实现完整测试覆盖
4. 使用 Python 生成器、queue.Queue 等特性实现架构模式
5. 独立目录结构清晰展示架构差异
6. 完整的属性测试验证系统正确性

系统规模控制在 500-700 行代码，每种架构 150-300 行，适合教学和实验目的。
