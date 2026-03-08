"""Streamlit dashboard for log analysis system."""

import streamlit as st
import requests
import time
import pandas as pd

# API base URL
API_BASE_URL = "http://localhost:8000/api"


def main():
    """Main dashboard application."""
    st.set_page_config(
        page_title="实时日志分析系统",
        page_icon="📊",
        layout="wide"
    )
    
    st.title("📊 实时日志分析系统")
    st.markdown("---")
    
    # Architecture selection
    col1, col2 = st.columns([2, 1])
    
    with col1:
        architecture = st.selectbox(
            "选择架构风格",
            ["pipe_filter", "layered", "event_driven"],
            format_func=lambda x: {
                "pipe_filter": "🔄 管道-过滤器架构 (Pipe-Filter)",
                "layered": "📚 分层架构 (Layered)",
                "event_driven": "⚡ 事件驱动架构 (Event-Driven)"
            }[x]
        )
    
    with col2:
        log_count = st.number_input(
            "日志数量",
            min_value=10,
            max_value=10000,
            value=100,
            step=10
        )
    
    # Configuration sidebar
    with st.sidebar:
        st.header("⚙️ 配置参数")
        
        log_rate = st.slider("日志生成速率 (条/秒)", 10, 1000, 100)
        
        st.subheader("日志级别分布")
        info_ratio = st.slider("INFO 比例", 0.0, 1.0, 0.7, 0.05)
        warn_ratio = st.slider("WARN 比例", 0.0, 1.0, 0.2, 0.05)
        error_ratio = st.slider("ERROR 比例", 0.0, 1.0, 0.1, 0.05)
        
        # Normalize ratios
        total_ratio = info_ratio + warn_ratio + error_ratio
        if total_ratio > 0:
            info_ratio /= total_ratio
            warn_ratio /= total_ratio
            error_ratio /= total_ratio
        
        st.info(f"归一化后: INFO={info_ratio:.2f}, WARN={warn_ratio:.2f}, ERROR={error_ratio:.2f}")
    
    # Control buttons
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("▶️ 启动分析", use_container_width=True):
            config = {
                "log_rate": log_rate,
                "info_ratio": info_ratio,
                "warn_ratio": warn_ratio,
                "error_ratio": error_ratio
            }
            
            try:
                response = requests.post(
                    f"{API_BASE_URL}/start",
                    json={
                        "architecture": architecture,
                        "log_count": log_count,
                        "config": config
                    }
                )
                if response.status_code == 200:
                    st.success(f"✅ 已启动 {architecture} 架构分析")
                else:
                    st.error(f"❌ 启动失败: {response.text}")
            except Exception as e:
                st.error(f"❌ 连接API失败: {e}")
                st.info("💡 请确保API服务已启动: uvicorn src.api.main:app --reload")
    
    with col2:
        if st.button("⏹️ 停止分析", use_container_width=True):
            try:
                response = requests.post(f"{API_BASE_URL}/stop/{architecture}")
                if response.status_code == 200:
                    st.success("✅ 已停止分析")
                else:
                    st.error(f"❌ 停止失败: {response.text}")
            except Exception as e:
                st.error(f"❌ 连接API失败: {e}")
    
    with col3:
        auto_refresh = st.checkbox("🔄 自动刷新", value=False)
    
    st.markdown("---")
    
    # Statistics display
    st.header("📈 实时统计")
    
    # Placeholder for statistics
    stats_placeholder = st.empty()
    chart_placeholder = st.empty()
    
    # Get statistics
    try:
        response = requests.get(f"{API_BASE_URL}/statistics/{architecture}")
        if response.status_code == 200:
            stats = response.json()
            
            with stats_placeholder.container():
                col1, col2, col3, col4 = st.columns(4)
                
                col1.metric(
                    label="ℹ️ INFO",
                    value=stats["info"],
                    delta=None
                )
                col2.metric(
                    label="⚠️ WARN",
                    value=stats["warn"],
                    delta=None
                )
                col3.metric(
                    label="❌ ERROR",
                    value=stats["error"],
                    delta=None
                )
                col4.metric(
                    label="📊 吞吐量",
                    value=f"{stats['throughput']:.1f}",
                    delta="条/秒"
                )
            
            # Chart
            with chart_placeholder.container():
                df = pd.DataFrame({
                    "级别": ["INFO", "WARN", "ERROR"],
                    "数量": [stats["info"], stats["warn"], stats["error"]]
                })
                st.bar_chart(df.set_index("级别"))
        else:
            st.info("📭 暂无统计数据，请先启动分析")
    except Exception as e:
        st.warning(f"⚠️ 无法获取统计数据: {e}")
        st.info("💡 请确保API服务已启动")
    
    # Auto refresh
    if auto_refresh:
        time.sleep(1)
        st.rerun()
    
    # Architecture comparison
    st.markdown("---")
    st.header("🔍 架构对比")
    
    try:
        response = requests.get(f"{API_BASE_URL}/metrics")
        if response.status_code == 200:
            metrics = response.json()
            
            comparison_df = pd.DataFrame(metrics).T
            comparison_df.index.name = "架构"
            
            st.dataframe(
                comparison_df,
                use_container_width=True
            )
        else:
            st.info("📭 暂无度量数据")
    except Exception as e:
        st.warning(f"⚠️ 无法获取度量数据: {e}")


if __name__ == "__main__":
    main()
