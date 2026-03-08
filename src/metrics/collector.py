"""
质量属性度量收集器

收集和分析三种架构的质量属性指标，包括：
- 可扩展性指标（组件数量、耦合度）
- 可维护性指标（代码行数、复杂度）
- 性能指标（吞吐量、延迟、内存使用）
"""

import os
import time
import psutil
import platform
from dataclasses import dataclass, asdict
from typing import Dict, List, Any
from pathlib import Path
import json


@dataclass
class QualityMetrics:
    """质量属性度量数据类"""
    architecture: str
    
    # 可扩展性指标
    component_count: int
    coupling_degree: float
    cohesion_degree: float
    
    # 可维护性指标
    lines_of_code: int
    file_count: int
    avg_lines_per_file: float
    
    # 性能指标
    throughput: float  # 每秒处理日志数
    avg_latency_ms: float  # 平均延迟（毫秒）
    p99_latency_ms: float  # P99 延迟（毫秒）
    memory_usage_mb: float  # 内存使用（MB）
    
    # 复杂度指标
    complexity_score: float  # 1-10 分，越低越好


class MetricsCollector:
    """度量收集器"""
    
    def __init__(self):
        self.project_root = Path(__file__).parent.parent.parent
        
    def collect_metrics(self, architecture: str) -> QualityMetrics:
        """
        收集指定架构的所有度量指标
        
        Args:
            architecture: 架构名称 ('pipe_filter', 'layered', 'event_driven')
            
        Returns:
            QualityMetrics: 质量度量数据
        """
        # 收集静态指标
        component_count = self._count_components(architecture)
        coupling = self._calculate_coupling(architecture)
        cohesion = self._calculate_cohesion(architecture)
        loc, file_count = self._count_lines_of_code(architecture)
        avg_loc = loc / file_count if file_count > 0 else 0
        complexity = self._calculate_complexity(architecture)
        
        # 收集性能指标（运行基准测试）
        perf_metrics = self._run_performance_test(architecture)
        
        return QualityMetrics(
            architecture=architecture,
            component_count=component_count,
            coupling_degree=coupling,
            cohesion_degree=cohesion,
            lines_of_code=loc,
            file_count=file_count,
            avg_lines_per_file=avg_loc,
            throughput=perf_metrics['throughput'],
            avg_latency_ms=perf_metrics['avg_latency'],
            p99_latency_ms=perf_metrics['p99_latency'],
            memory_usage_mb=perf_metrics['memory_mb'],
            complexity_score=complexity
        )
    
    def _count_components(self, architecture: str) -> int:
        """统计组件数量"""
        arch_path = self.project_root / 'src' / architecture
        if not arch_path.exists():
            return 0
        
        # 统计类和函数数量
        component_count = 0
        for py_file in arch_path.glob('*.py'):
            if py_file.name == '__init__.py':
                continue
            with open(py_file, 'r', encoding='utf-8') as f:
                content = f.read()
                # 简单统计 class 和 def 关键字
                component_count += content.count('class ')
                component_count += content.count('def ') - content.count('def __')
        
        return component_count
    
    def _calculate_coupling(self, architecture: str) -> float:
        """
        计算耦合度
        
        耦合度 = 外部依赖数 / 总组件数
        越低越好（0-1之间）
        """
        arch_path = self.project_root / 'src' / architecture
        if not arch_path.exists():
            return 0.0
        
        total_imports = 0
        external_imports = 0
        
        for py_file in arch_path.glob('*.py'):
            if py_file.name == '__init__.py':
                continue
            with open(py_file, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if line.startswith('import ') or line.startswith('from '):
                        total_imports += 1
                        # 外部依赖：不是当前架构内的导入
                        if architecture not in line and 'src.common' not in line:
                            external_imports += 1
        
        return external_imports / total_imports if total_imports > 0 else 0.0
    
    def _calculate_cohesion(self, architecture: str) -> float:
        """
        计算内聚度
        
        内聚度 = 内部依赖数 / 总依赖数
        越高越好（0-1之间）
        """
        coupling = self._calculate_coupling(architecture)
        return 1.0 - coupling
    
    def _count_lines_of_code(self, architecture: str) -> tuple[int, int]:
        """
        统计代码行数
        
        Returns:
            (总行数, 文件数)
        """
        arch_path = self.project_root / 'src' / architecture
        if not arch_path.exists():
            return 0, 0
        
        total_lines = 0
        file_count = 0
        
        for py_file in arch_path.glob('*.py'):
            if py_file.name == '__init__.py':
                continue
            file_count += 1
            with open(py_file, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                # 只统计非空行和非注释行
                code_lines = [l for l in lines if l.strip() and not l.strip().startswith('#')]
                total_lines += len(code_lines)
        
        return total_lines, file_count
    
    def _calculate_complexity(self, architecture: str) -> float:
        """
        计算复杂度评分（1-10分，越低越好）
        
        基于以下因素：
        - 文件数量
        - 平均每文件行数
        - 嵌套层次
        """
        loc, file_count = self._count_lines_of_code(architecture)
        if file_count == 0:
            return 0.0
        
        avg_loc = loc / file_count
        
        # 简单的复杂度评分公式
        # 文件越多、每文件行数越多，复杂度越高
        complexity = min(10.0, (file_count * 0.5) + (avg_loc / 50))
        
        return round(complexity, 2)
    
    def _run_performance_test(self, architecture: str) -> Dict[str, float]:
        """
        运行性能基准测试
        
        Returns:
            性能指标字典
        """
        from src.common.models import Configuration, LogLevel
        from src.common.generator import LogGenerator
        
        # 创建测试配置
        config = Configuration(
            log_rate=1000,
            info_ratio=0.7,
            warn_ratio=0.2,
            error_ratio=0.1,
            filter_levels=[LogLevel.INFO, LogLevel.WARN, LogLevel.ERROR],
            output_format='text'
        )
        
        # 生成测试数据
        generator = LogGenerator(config)
        test_logs = list(generator.generate(count=1000))
        
        # 记录初始内存
        process = psutil.Process()
        initial_memory = process.memory_info().rss / 1024 / 1024  # MB
        
        # 运行测试
        latencies = []
        start_time = time.time()
        
        for log_text in test_logs:
            log_start = time.time()
            self._process_log(architecture, log_text, config)
            log_end = time.time()
            latencies.append((log_end - log_start) * 1000)  # 转换为毫秒
        
        end_time = time.time()
        
        # 记录最终内存
        final_memory = process.memory_info().rss / 1024 / 1024  # MB
        memory_used = final_memory - initial_memory
        
        # 计算指标
        total_time = end_time - start_time
        throughput = len(test_logs) / total_time if total_time > 0 else 0
        avg_latency = sum(latencies) / len(latencies) if latencies else 0
        latencies_sorted = sorted(latencies)
        p99_index = int(len(latencies_sorted) * 0.99)
        p99_latency = latencies_sorted[p99_index] if latencies_sorted else 0
        
        return {
            'throughput': round(throughput, 2),
            'avg_latency': round(avg_latency, 4),
            'p99_latency': round(p99_latency, 4),
            'memory_mb': round(memory_used, 2)
        }
    
    def _process_log(self, architecture: str, log_text: str, config: Configuration):
        """处理单条日志（用于性能测试）"""
        try:
            if architecture == 'pipe_filter':
                from src.pipe_filter.pipeline import run_pipeline
                from src.common.models import Statistics
                stats = Statistics()
                # 简化的管道处理
                run_pipeline([log_text], config, stats)
            
            elif architecture == 'layered':
                from src.layered.presentation import InputHandler
                from src.layered.business import LogParser, LogFilter, StatisticsAggregator
                from src.layered.data import LogRepository, StatisticsStore
                
                repo = LogRepository()
                stats_store = StatisticsStore()
                parser = LogParser()
                filter_comp = LogFilter(config.filter_levels)
                aggregator = StatisticsAggregator(stats_store)
                handler = InputHandler(parser, filter_comp, aggregator, repo)
                
                handler.process_log(log_text)
            
            elif architecture == 'event_driven':
                from src.event_driven.event_bus import EventBus
                from src.event_driven.components import LogReceiver
                
                bus = EventBus()
                receiver = LogReceiver(bus)
                receiver.receive_log(log_text)
        
        except Exception:
            pass  # 忽略测试中的错误
    
    def compare_architectures(self) -> Dict[str, Any]:
        """
        对比所有架构的质量属性
        
        Returns:
            对比报告字典
        """
        architectures = ['pipe_filter', 'layered', 'event_driven']
        metrics_list = []
        
        for arch in architectures:
            try:
                metrics = self.collect_metrics(arch)
                metrics_list.append(metrics)
            except Exception as e:
                print(f"收集 {arch} 度量时出错: {e}")
        
        # 生成对比报告
        report = {
            'timestamp': time.strftime('%Y-%m-%d %H:%M:%S'),
            'environment': {
                'os': platform.system(),
                'os_version': platform.version(),
                'python_version': platform.python_version(),
                'cpu_count': psutil.cpu_count(),
                'total_memory_gb': round(psutil.virtual_memory().total / 1024 / 1024 / 1024, 2)
            },
            'metrics': [asdict(m) for m in metrics_list],
            'summary': self._generate_summary(metrics_list)
        }
        
        return report
    
    def _generate_summary(self, metrics_list: List[QualityMetrics]) -> Dict[str, Any]:
        """生成对比摘要"""
        if not metrics_list:
            return {}
        
        # 找出各项指标的最佳架构
        best_throughput = max(metrics_list, key=lambda m: m.throughput)
        best_latency = min(metrics_list, key=lambda m: m.avg_latency_ms)
        best_memory = min(metrics_list, key=lambda m: m.memory_usage_mb)
        best_maintainability = min(metrics_list, key=lambda m: m.complexity_score)
        best_cohesion = max(metrics_list, key=lambda m: m.cohesion_degree)
        
        return {
            'best_performance': best_throughput.architecture,
            'best_latency': best_latency.architecture,
            'best_memory': best_memory.architecture,
            'best_maintainability': best_maintainability.architecture,
            'best_cohesion': best_cohesion.architecture
        }
    
    def save_report(self, report: Dict[str, Any], filename: str = 'metrics_report.json'):
        """保存度量报告到文件"""
        report_path = self.project_root / 'docs' / filename
        with open(report_path, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        print(f"度量报告已保存到: {report_path}")


def generate_comprehensive_report():
    """生成综合度量报告（包含基准测试结果）"""
    from src.metrics.benchmark import PerformanceBenchmark
    
    print("正在收集质量属性度量...")
    collector = MetricsCollector()
    metrics_report = collector.compare_architectures()
    
    print("\n正在运行性能基准测试...")
    benchmark = PerformanceBenchmark()
    benchmark_results = benchmark.run_all_benchmarks()
    
    # 合并报告
    comprehensive_report = {
        **metrics_report,
        'benchmark_results': {}
    }
    
    for arch, results in benchmark_results.items():
        comprehensive_report['benchmark_results'][arch] = [
            {
                'test_name': r.test_name,
                'throughput': r.throughput_per_second,
                'avg_latency_ms': r.avg_latency_ms,
                'p99_latency_ms': r.p99_latency_ms,
                'memory_increase_mb': r.memory_increase_mb
            }
            for r in results
        ]
    
    # 保存综合报告
    collector.save_report(comprehensive_report, 'comprehensive_metrics_report.json')
    
    print("\n" + "="*80)
    print("综合度量报告生成完成！")
    print("="*80)
    
    return comprehensive_report


if __name__ == '__main__':
    report = generate_comprehensive_report()
    print(json.dumps(report, indent=2, ensure_ascii=False))
