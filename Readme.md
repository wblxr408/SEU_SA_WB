# 实时日志分析系统

一个用于软件体系结构实验的实时日志分析系统，使用 Python 3.10+ 实现三种不同的架构风格。

## 📋 项目概述

本系统展示了三种经典软件架构风格的实现和对比：

- **🔄 管道-过滤器架构** (Pipe-Filter): 数据流驱动，过滤器独立可组合
- **📚 分层架构** (Layered): 层次分离，单向依赖，关注点分离
- **⚡ 事件驱动架构** (Event-Driven): 松耦合，异步通信，事件驱动

## 🛠️ 技术栈

- **后端**: Python 3.10+
- **Web 框架**: FastAPI (REST API)
- **可视化**: Streamlit (纯 Python 界面)
- **测试**: pytest + hypothesis (属性测试)
- **配置**: YAML

## 📁 项目结构

```
real-time-log-analysis/
├── src/
│   ├── common/          # 共享组件 (数据模型、解析器、生成器)
│   ├── pipe_filter/     # 管道-过滤器架构实现
│   ├── layered/         # 分层架构实现
│   ├── event_driven/    # 事件驱动架构实现
│   ├── api/             # FastAPI REST API
│   ├── ui/              # Streamlit 可视化界面
│   └── metrics/         # 质量属性度量
├── tests/               # 测试代码
├── docs/                # 文档和架构图
├── config/              # 配置文件
├── main.py              # 命令行入口
└── requirements.txt     # 依赖包
```

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 运行方式

#### 方式一：命令行运行

```bash
# 使用管道-过滤器架构
python main.py --architecture pipe_filter --log-count 100

# 使用分层架构
python main.py --architecture layered --log-count 100

# 使用事件驱动架构
python main.py --architecture event_driven --log-count 100

# 使用自定义配置
python main.py --architecture pipe_filter --config config/default_config.yaml
```

#### 方式二：Web 界面（推荐）

**快捷方式（Windows）：** 双击 `start_api.bat` 和 `start_ui.bat`

**手动启动：**

1. 启动 API 服务：
```bash
uvicorn src.api.main:app --reload --host 0.0.0.0
```

2. 在新终端启动 Streamlit 界面：
```bash
streamlit run src/ui/dashboard.py
```

3. 打开浏览器访问：`http://localhost:8501`

> 💡 **注意：** 如遇到"访问被拒绝"，请确保使用 `--host 0.0.0.0` 参数启动 API

### 3. API 文档

启动 API 服务后，访问：
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## ✨ 功能特性

### 核心功能
- ✅ 模拟日志流生成（可配置速率和级别分布）
- ✅ 三种架构风格独立实现
- ✅ 实时统计展示（INFO/WARN/ERROR 计数）
- ✅ 日志解析和过滤
- ✅ 线程安全的统计聚合

### 可视化界面
- 📊 实时统计仪表板
- 📈 日志级别分布图表
- ⚙️ 可配置参数（日志速率、级别比例）
- 🔄 自动刷新功能
- 🔍 架构对比视图

### API 端点
- `POST /api/start` - 启动日志分析
- `GET /api/statistics/{architecture}` - 获取实时统计
- `POST /api/stop/{architecture}` - 停止分析
- `GET /api/metrics` - 获取质量属性度量

## 📊 架构对比

| 维度 | 管道-过滤器 | 分层架构 | 事件驱动 |
|------|------------|----------|----------|
| 数据处理效率 | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| 可扩展性 | ⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| 模块耦合度 | ⭐⭐⭐⭐⭐ (低) | ⭐⭐⭐ (中) | ⭐⭐⭐⭐⭐ (低) |
| 实现复杂度 | ⭐⭐⭐⭐⭐ (简单) | ⭐⭐⭐⭐⭐ (简单) | ⭐⭐⭐ (中等) |
| 适用场景 | 数据流处理 | 通用应用 | 大型分布式系统 |

详细对比见 `docs/architecture_diagrams.md`

## 🧪 测试

### 运行所有测试
```bash
pytest tests/
```

### 运行测试并查看覆盖率
```bash
pytest tests/ --cov=src --cov-report=html
```

### 运行属性测试
```bash
pytest tests/ -m property_test
```

## 📖 文档

- [架构图文档](docs/architecture_diagrams.md) - 详细的架构图和组件说明
- [需求文档](.kiro/specs/real-time-log-analysis-system/requirements.md) - 完整的需求规格
- [设计文档](.kiro/specs/real-time-log-analysis-system/design.md) - 详细的设计说明
- [任务列表](.kiro/specs/real-time-log-analysis-system/tasks.md) - 实现任务清单

## ⚙️ 配置

配置文件位于 `config/default_config.yaml`：

```yaml
# 日志生成速率 (条/秒)
log_rate: 100

# 日志级别分布比例 (必须和为 1.0)
info_ratio: 0.7
warn_ratio: 0.2
error_ratio: 0.1

# 过滤级别 (null 表示所有级别)
filter_levels: null

# 输出格式: "json" 或 "text"
output_format: "json"
```

## 🎯 实验目标

本系统用于软件体系结构实验，展示：

1. **架构风格对比** - 三种经典架构的实现差异
2. **质量属性分析** - 可扩展性、可维护性、性能、耦合度
3. **架构决策** - 不同架构的权衡和适用场景
4. **实践应用** - 真实可运行的系统实现

## 📝 代码规模

- 管道-过滤器架构: ~200 行
- 分层架构: ~250 行
- 事件驱动架构: ~280 行
- 共享组件: ~300 行
- 总计: ~1000 行

## 🤝 贡献

这是一个教学实验项目，欢迎提出改进建议。

## 📄 许可

wblxr408 有权授权的原创部分采用 [MITNC-1.0](LICENSE)。
