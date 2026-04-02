# VSCode 配置指南

## 🎯 快速设置

### 1. 选择 Python 解释器

1. 按 `Ctrl + Shift + P` 打开命令面板
2. 输入 `Python: Select Interpreter`
3. 选择 `Python 3.13 (SEU_SA_WB) D:/SEU_SA_WB/.venv/Scripts/python.exe`

### 2. 验证配置

在 VSCode 底部状态栏应该显示：
```
🐍 Python 3.13 (SEU_SA_WB)
```

## 🚀 运行项目

### 方法一：使用 Tasks (推荐)

1. 按 `Ctrl + Shift + P`
2. 输入 `Tasks: Run Task`
3. 选择以下任务之一：
   - **启动完整系统** - 同时启动 API 和 UI
   - **启动 API 服务** - 仅启动 FastAPI
   - **启动 Streamlit 界面** - 仅启动 Web 界面
   - **运行测试** - 运行 pytest 测试
   - **运行测试(带覆盖率)** - 生成覆盖率报告

### 方法二：使用调试器

1. 切换到调试视图 (`Ctrl + Shift + D`)
2. 选择以下配置之一：
   - **Python: FastAPI** - 调试 API 服务
   - **Python: Streamlit** - 调试 Web 界面
   - **Python: Main (Pipe-Filter)** - 运行管道过滤器架构
   - **Python: Main (Layered)** - 运行分层架构
   - **Python: Main (Event-Driven)** - 运行事件驱动架构
   - **Python: Pytest** - 调试测试
3. 按 `F5` 开始调试

### 方法三：使用终端

1. 打开终端 (`Ctrl + ~`)
2. 虚拟环境会自动激活
3. 运行命令：

```bash
# 启动 API
uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000

# 启动 UI (新终端)
streamlit run src/ui/dashboard.py

# 运行测试
pytest tests/ -v
```

## 🔧 已配置的功能

### Python 环境
- ✅ 自动使用虚拟环境 `.venv`
- ✅ 自动激活虚拟环境
- ✅ PYTHONPATH 已配置

### 代码质量
- ✅ Flake8 代码检查
- ✅ Pytest 测试框架
- ✅ 代码格式化建议

### 调试配置
- ✅ FastAPI 调试
- ✅ Streamlit 调试
- ✅ Pytest 测试调试
- ✅ 三种架构的独立调试配置

### 文件管理
- ✅ 隐藏 `__pycache__`
- ✅ 隐藏 `.pyc` 文件
- ✅ 显示 `.venv` 文件夹
- ✅ YAML 文件支持

## 🎨 推荐扩展

打开项目后，VSCode 会提示安装以下扩展：
- **Python** - Python 语言支持
- **Pylance** - 高级 Python 语言服务
- **Python Debugger** - Python 调试器
- **YAML** - YAML 语言支持

## ⌨️ 常用快捷键

| 快捷键 | 功能 |
|--------|------|
| `Ctrl + Shift + P` | 命令面板 |
| `Ctrl + ~` | 打开终端 |
| `F5` | 开始调试 |
| `Ctrl + Shift + D` | 调试视图 |
| `Ctrl + Shift + E` | 文件浏览器 |
| `Ctrl + Shift + F` | 全局搜索 |
| `Ctrl + P` | 快速打开文件 |

## 🐛 故障排除

### 问题 1: 虚拟环境未激活

**解决方案:**
1. 关闭所有终端
2. 按 `Ctrl + Shift + P`
3. 输入 `Python: Select Interpreter`
4. 选择 `.venv` 中的 Python
5. 重新打开终端

### 问题 2: 模块导入错误

**解决方案:**
```bash
# 在终端中安装依赖
pip install -r requirements.txt
```

### 问题 3: 访问被拒绝

**解决方案:**
- 确保使用 `--host 0.0.0.0` 启动 API
- 检查 `.streamlit/config.toml` 配置
- 关闭防火墙或添加例外

### 问题 4: 端口被占用

**解决方案:**
```bash
# 查看端口占用
netstat -ano | grep :8000
netstat -ano | grep :8501

# 杀死进程 (Windows)
taskkill /PID <进程ID> /F
```

## 📚 更多资源

- [FastAPI 文档](https://fastapi.tiangolo.com/)
- [Streamlit 文档](https://docs.streamlit.io/)
- [VSCode Python 教程](https://code.visualstudio.com/docs/python/python-tutorial)
