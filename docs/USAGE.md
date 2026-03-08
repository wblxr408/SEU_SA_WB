# 使用说明

## 快速开始

### 1. 环境准备

确保已安装 Python 3.10 或更高版本：

```bash
python --version
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 运行系统

#### 方式一：命令行模式

最简单的方式，直接运行：

```bash
# 使用管道-过滤器架构处理 100 条日志
python main.py --architecture pipe_filter --log-count 100

# 使用分层架构
python main.py --architecture layered --log-count 200

# 使用事件驱动架构
python main.py --architecture event_driven --log-count 150
```

输出示例：
```
Starting pipe_filter architecture...
Processing 100 logs...

=== Statistics ===
INFO:  70
WARN:  20
ERROR: 10
TOTAL: 100
Throughput: 1234.56 logs/sec
```

#### 方式二：Web 界面（推荐）

1. **启动 API 服务**（终端 1）：
```bash
# Windows
scripts\start_api.bat

# Linux/Mac
bash scripts/start_api.sh
```

或直接运行：
```bash
uvicorn src.api.main:app --reload
```

API 服务将在 `http://localhost:8000` 启动

2. **启动 Streamlit 界面**（终端 2）：
```bash
# Windows
scripts\start_ui.bat

# Linux/Mac
bash scripts/start_ui.sh
```

或直接运行：
```bash
streamlit run src/ui/dashboard.py
```

界面将在 `http://localhost:8501` 打开

3. **使用界面**：
   - 选择架构风格（管道-过滤器、分层、事件驱动）
   - 配置参数（日志数量、生成速率、级别分布）
   - 点击"启动分析"按钮
   - 查看实时统计和图表
   - 可选择"自动刷新"实时更新数据

## 配置说明

### 配置文件

编辑 `config/default_config.yaml`：

```yaml
# 日志生成速率 (条/秒)
log_rate: 100

# 日志级别分布比例 (必须和为 1.0)
info_ratio: 0.7  # 70% INFO
warn_ratio: 0.2  # 20% WARN
error_ratio: 0.1 # 10% ERROR

# 过滤级别 (null 表示所有级别)
filter_levels: null
# 或指定特定级别:
# filter_levels: ["ERROR", "WARN"]

# 输出格式
output_format: "json"  # 或 "text"
```

### 使用自定义配置

```bash
python main.py --architecture pipe_filter --config my_config.yaml
```

## API 使用

### 查看 API 文档

启动 API 服务后，访问：
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### API 端点示例

#### 1. 启动分析

```bash
curl -X POST "http://localhost:8000/api/start" \
  -H "Content-Type: application/json" \
  -d '{
    "architecture": "pipe_filter",
    "log_count": 100,
    "config": {
      "log_rate": 100,
      "info_ratio": 0.7,
      "warn_ratio": 0.2,
      "error_ratio": 0.1
    }
  }'
```

响应：
```json
{
  "status": "started",
  "architecture": "pipe_filter",
  "log_count": 100
}
```

#### 2. 获取统计

```bash
curl "http://localhost:8000/api/statistics/pipe_filter"
```

响应：
```json
{
  "info": 70,
  "warn": 20,
  "error": 10,
  "total": 100,
  "throughput": 1234.56
}
```

#### 3. 停止分析

```bash
curl -X POST "http://localhost:8000/api/stop/pipe_filter"
```

#### 4. 获取质量度量

```bash
curl "http://localhost:8000/api/metrics"
```

## 测试

### 运行所有测试

```bash
# Windows
scripts\run_tests.bat

# Linux/Mac
bash scripts/run_tests.sh
```

或直接运行：
```bash
pytest tests/ -v
```

### 查看测试覆盖率

```bash
pytest tests/ --cov=src --cov-report=html
```

然后打开 `htmlcov/index.html` 查看详细报告

### 运行特定测试

```bash
# 只测试共享组件
pytest tests/test_common.py -v

# 只测试管道-过滤器架构
pytest tests/test_pipe_filter.py -v
```

## 架构对比

### 三种架构的特点

#### 管道-过滤器架构
- **优点**: 数据流清晰，过滤器独立，易于组合
- **缺点**: 不适合复杂交互
- **适用**: 数据流处理、ETL 任务

#### 分层架构
- **优点**: 结构清晰，职责分离，易于理解
- **缺点**: 层间调用可能影响性能
- **适用**: 通用业务应用、Web 应用

#### 事件驱动架构
- **优点**: 松耦合，异步处理，高扩展性
- **缺点**: 实现复杂，调试困难
- **适用**: 大型分布式系统、微服务

### 性能对比

运行基准测试：
```bash
python main.py --architecture pipe_filter --log-count 10000
python main.py --architecture layered --log-count 10000
python main.py --architecture event_driven --log-count 10000
```

观察吞吐量（logs/sec）差异

## 常见问题

### Q: API 服务启动失败？
A: 检查端口 8000 是否被占用：
```bash
# Windows
netstat -ano | findstr :8000

# Linux/Mac
lsof -i :8000
```

### Q: Streamlit 界面无法连接 API？
A: 确保 API 服务已启动，检查 `src/ui/dashboard.py` 中的 `API_BASE_URL` 配置

### Q: 测试失败？
A: 确保所有依赖已安装：
```bash
pip install -r requirements.txt
```

### Q: 如何修改日志消息内容？
A: 编辑 `src/common/generator.py` 中的消息列表：
```python
INFO_MESSAGES = [
    "your custom message",
    ...
]
```

## 扩展开发

### 添加新的日志级别

1. 修改 `src/common/models.py`：
```python
class LogLevel(Enum):
    INFO = "INFO"
    WARN = "WARN"
    ERROR = "ERROR"
    DEBUG = "DEBUG"  # 新增
```

2. 更新生成器、解析器和统计逻辑

### 添加新的过滤器

在 `src/pipe_filter/filters.py` 中添加：
```python
def time_filter(start_time, end_time):
    def filter_func(logs):
        for log in logs:
            if start_time <= log.timestamp <= end_time:
                yield log
    return filter_func
```

### 添加新的统计维度

修改 `src/common/models.py` 中的 `Statistics` 类，添加新字段和计算逻辑

## 更多资源

- [架构图文档](architecture_diagrams.md)
- [需求文档](../.kiro/specs/real-time-log-analysis-system/requirements.md)
- [设计文档](../.kiro/specs/real-time-log-analysis-system/design.md)
