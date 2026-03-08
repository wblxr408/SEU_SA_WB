# 架构图文档

## 系统整体架构

```mermaid
graph TB
    subgraph "前端层"
        UI[Streamlit 可视化界面]
    end
    
    subgraph "API 层"
        API[FastAPI REST API]
    end
    
    subgraph "业务逻辑层"
        PF[管道-过滤器架构]
        LA[分层架构]
        ED[事件驱动架构]
    end
    
    subgraph "共享组件"
        Models[数据模型]
        Parser[日志解析器]
        Generator[日志生成器]
        Config[配置管理]
    end
    
    UI -->|HTTP| API
    API --> PF
    API --> LA
    API --> ED
    PF --> Models
    PF --> Parser
    PF --> Generator
    LA --> Models
    LA --> Parser
    LA --> Generator
    ED --> Models
    ED --> Parser
    ED --> Generator
```

## 管道-过滤器架构 (Pipe-Filter)

### 架构图

```mermaid
graph LR
    A[日志生成器] -->|原始日志文本| B[解析过滤器]
    B -->|LogEntry| C[级别过滤器]
    C -->|过滤后日志| D[统计过滤器]
    D -->|Statistics| E[输出过滤器]
    E -->|格式化输出| F[显示]
    
    style A fill:#e1f5ff
    style B fill:#fff3e0
    style C fill:#fff3e0
    style D fill:#fff3e0
    style E fill:#fff3e0
    style F fill:#e8f5e9
```

### 特征

- **数据流驱动**: 数据通过管道在过滤器间流动
- **过滤器独立性**: 每个过滤器可独立替换
- **可组合性**: 过滤器可以任意组合
- **并发处理**: 支持并发处理多条日志

### 组件说明

| 组件 | 功能 | 输入 | 输出 |
|------|------|------|------|
| 日志生成器 | 生成模拟日志 | 配置 | 日志文本流 |
| 解析过滤器 | 解析日志文本 | 日志文本 | LogEntry 对象 |
| 级别过滤器 | 按级别过滤 | LogEntry | 过滤后 LogEntry |
| 统计过滤器 | 统计日志数量 | LogEntry | (LogEntry, Statistics) |
| 输出过滤器 | 格式化输出 | (LogEntry, Statistics) | 格式化字符串 |

### 质量属性决策点

- **可扩展性**: 添加新过滤器无需修改现有过滤器
- **性能**: 使用生成器实现流式处理，内存占用低
- **耦合度**: 过滤器间通过数据流连接，耦合度低

## 分层架构 (Layered)

### 架构图

```mermaid
graph TB
    subgraph "表示层 (Presentation)"
        IH[InputHandler]
        OF[OutputFormatter]
    end
    
    subgraph "业务逻辑层 (Business Logic)"
        PS[LogParserService]
        FS[LogFilterService]
        SA[StatisticsAggregator]
    end
    
    subgraph "数据访问层 (Data Access)"
        LR[LogRepository]
        SS[StatisticsStore]
    end
    
    IH --> PS
    OF --> SA
    PS --> LR
    FS --> LR
    SA --> LR
    SA --> SS
    
    style IH fill:#e1f5ff
    style OF fill:#e1f5ff
    style PS fill:#fff3e0
    style FS fill:#fff3e0
    style SA fill:#fff3e0
    style LR fill:#e8f5e9
    style SS fill:#e8f5e9
```

### 特征

- **层次分离**: 三层结构清晰分离
- **单向依赖**: 上层只能调用相邻下层
- **关注点分离**: 每层职责明确

### 层次说明

| 层次 | 职责 | 组件 |
|------|------|------|
| 表示层 | 处理输入输出 | InputHandler, OutputFormatter |
| 业务逻辑层 | 实现核心逻辑 | LogParserService, LogFilterService, StatisticsAggregator |
| 数据访问层 | 管理数据存储 | LogRepository, StatisticsStore |

### 质量属性决策点

- **可维护性**: 层次清晰，易于理解和修改
- **可测试性**: 每层可独立测试
- **耦合度**: 层间通过接口通信，耦合度中等

## 事件驱动架构 (Event-Driven)

### 架构图

```mermaid
graph TB
    LR[LogReceiver] -->|LogReceivedEvent| EB[EventBus]
    EB --> PC[LogParserComponent]
    PC -->|LogParsedEvent| EB
    EB --> FC[LogFilterComponent]
    FC -->|LogFilteredEvent| EB
    EB --> SC[StatisticsComponent]
    SC -->|StatisticsUpdatedEvent| EB
    EB --> OC[OutputComponent]
    
    style LR fill:#e1f5ff
    style EB fill:#ffebee
    style PC fill:#fff3e0
    style FC fill:#fff3e0
    style SC fill:#fff3e0
    style OC fill:#e8f5e9
```

### 特征

- **松耦合**: 组件间无直接依赖
- **异步通信**: 通过事件总线异步通信
- **动态订阅**: 可动态添加/移除订阅者

### 事件流

```mermaid
sequenceDiagram
    participant LR as LogReceiver
    participant EB as EventBus
    participant PC as ParserComponent
    participant FC as FilterComponent
    participant SC as StatisticsComponent
    
    LR->>EB: LogReceivedEvent
    EB->>PC: 分发事件
    PC->>EB: LogParsedEvent
    EB->>FC: 分发事件
    FC->>EB: LogFilteredEvent
    EB->>SC: 分发事件
    SC->>EB: StatisticsUpdatedEvent
```

### 组件说明

| 组件 | 订阅事件 | 发布事件 |
|------|----------|----------|
| LogReceiver | - | LogReceivedEvent |
| LogParserComponent | LogReceivedEvent | LogParsedEvent |
| LogFilterComponent | LogParsedEvent | LogFilteredEvent |
| StatisticsComponent | LogFilteredEvent | StatisticsUpdatedEvent |
| OutputComponent | StatisticsUpdatedEvent | - |

### 质量属性决策点

- **可扩展性**: 添加新组件只需订阅/发布事件
- **并发性**: 事件异步处理，支持高并发
- **耦合度**: 组件间完全解耦，耦合度最低

## 架构对比

| 维度 | 管道-过滤器 | 分层架构 | 事件驱动 |
|------|------------|----------|----------|
| 数据流 | 同步流式 | 同步调用 | 异步事件 |
| 耦合度 | 低 | 中 | 最低 |
| 复杂度 | 低 | 低 | 中 |
| 可扩展性 | 中 | 中 | 高 |
| 性能 | 高 | 中 | 高 |
| 适用场景 | 数据流处理 | 通用应用 | 大型分布式系统 |

## 共享组件

### 数据模型

```mermaid
classDiagram
    class LogLevel {
        <<enumeration>>
        INFO
        WARN
        ERROR
    }
    
    class LogEntry {
        +datetime timestamp
        +LogLevel level
        +str message
        +__str__() str
    }
    
    class Statistics {
        +int info_count
        +int warn_count
        +int error_count
        +int total_count
        +float throughput
        +increment(level)
        +reset()
        +to_dict() dict
    }
    
    class Configuration {
        +int log_rate
        +float info_ratio
        +float warn_ratio
        +float error_ratio
        +list filter_levels
        +str output_format
    }
    
    LogEntry --> LogLevel
    Statistics --> LogLevel
    Configuration --> LogLevel
```

### 核心流程

```mermaid
flowchart TD
    Start[开始] --> Generate[生成日志]
    Generate --> Parse[解析日志]
    Parse --> Filter[过滤日志]
    Filter --> Aggregate[统计聚合]
    Aggregate --> Output[输出结果]
    Output --> End[结束]
    
    style Start fill:#e8f5e9
    style Generate fill:#fff3e0
    style Parse fill:#fff3e0
    style Filter fill:#fff3e0
    style Aggregate fill:#fff3e0
    style Output fill:#fff3e0
    style End fill:#e8f5e9
```

## 部署架构

```mermaid
graph TB
    subgraph "客户端"
        Browser[浏览器]
    end
    
    subgraph "服务器"
        Streamlit[Streamlit UI<br/>:8501]
        FastAPI[FastAPI<br/>:8000]
        
        subgraph "分析引擎"
            PF[Pipe-Filter]
            LA[Layered]
            ED[Event-Driven]
        end
    end
    
    Browser -->|HTTP| Streamlit
    Streamlit -->|REST API| FastAPI
    FastAPI --> PF
    FastAPI --> LA
    FastAPI --> ED
```
