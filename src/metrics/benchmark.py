"""
性能基准测试模块

对三种架构进行详细的性能测试，包括：
- 吞吐量测试
- 延迟测试
- 内存使用测试
"""

import time
import psutil
import statistics
from typing import Dict, List, Tuple
from dataclasses import dataclass, asdict

from src.common.models import Configuration, LogLevel, Statistics
from src.common.generator import LogGenerator


@dataclass
class BenchmarkResult:
    """基准测试结果"""
    architecture: str
    test_name: str
    
    # 吞吐量指标
    total_logs: int
    total_time_seconds: float
    throughput_per_second: float
    
    # 延迟指标
    avg_latency_ms: float
    median_latency_ms: float
    p95_latency_ms: float
    p99_latency_ms: float
    max_latency_ms: float
    
    # 内存指标
    initial_memory_mb: float
    peak_memory_mb: float
    final_memory_mb: float
    memory_increase_mb: float


class PerformanceBenchmark:
    """性能基准测试器"""
    
    def __init__(self):
        self.process = psutil.Process()
        
    def run_all_benchmarks(self) -> Dict[str, List[BenchmarkResult]]:
        """
        运行所有架构的基准测试
        
        Returns:
            测试结果字典，按架构分组
        """
        architectures = ['pipe_filter', 'layered', 'event_driven']
        results = {}
        
        for arch in architectures:
            print(f"\n{'='*60}")
            print(f"开始测试架构: {arch}")
            print(f"{'='*60}")
            
            arch_results = []
            
            # 测试1: 小规模吞吐量测试 (100条日志)
            result = self.benchmark_throughput(arch, log_count=100, test_name='small_throughput')
            arch_results.append(result)
            print(f"✓ 小规模吞吐量测试完成: {result.throughput_per_second:.2f} logs/sec")
            
            # 测试2: 中规模吞吐量测试 (1000条日志)
            result = self.benchmark_throughput(arch, log_count=1000, test_name='medium_throughput')
            arch_results.append(result)
            print(f"✓ 中规模吞吐量测试完成: {result.throughput_per_second:.2f} logs/sec")
            
            # 测试3: 大规模吞吐量测试 (5000条日志)
            result = self.benchmark_throughput(arch, log_count=5000, test_name='large_throughput')
            arch_results.append(result)
            print(f"✓ 大规模吞吐量测试完成: {result.throughput_per_second:.2f} logs/sec")
            
            # 测试4: 延迟测试
            result = self.benchmark_latency(arch, log_count=1000)
            arch_results.append(result)
            print(f"✓ 延迟测试完成: 平均 {result.avg_latency_ms:.4f}ms, P99 {result.p99_latency_ms:.4f}ms")
            
            # 测试5: 内存使用测试
            result = self.benchmark_memory(arch, log_count=10000)
            arch_results.append(result)
            print(f"✓ 内存测试完成: 增加 {result.memory_increase_mb:.2f}MB")
            
            results[arch] = arch_results
        
        return results
    
    def benchmark_throughput(self, architecture: str, log_count: int, test_name: str = 'throughput') -> BenchmarkResult:
        """
        吞吐量测试
        
        Args:
            architecture: 架构名称
            log_count: 测试日志数量
            test_name: 测试名称
            
        Returns:
            BenchmarkResult: 测试结果
        """
        # 准备测试数据
        config = Configuration(
            log_rate=1000,
            info_ratio=0.7,
            warn_ratio=0.2,
            error_ratio=0.1,
            filter_levels=[LogLevel.INFO, LogLevel.WARN, LogLevel.ERROR],
            output_format='text'
        )
        
        generator = LogGenerator(config)
        test_logs = list(generator.generate(count=log_count))
        
        # 记录初始内存
        initial_memory = self.process.memory_info().rss / 1024 / 1024
        
        # 运行测试
        latencies = []
        start_time = time.time()
        
        for log_text in test_logs:
            log_start = time.time()
            self._process_log(architecture, log_text, config)
            log_end = time.time()
            latencies.append((log_end - log_start) * 1000)
        
        end_time = time.time()
        
        # 记录最终内存
        final_memory = self.process.memory_info().rss / 1024 / 1024
        
        # 计算指标
        total_time = end_time - start_time
        throughput = log_count / total_time if total_time > 0 else 0
        
        latencies_sorted = sorted(latencies)
        avg_latency = statistics.mean(latencies) if latencies else 0
        median_latency = statistics.median(latencies) if latencies else 0
        p95_latency = latencies_sorted[int(len(latencies_sorted) * 0.95)] if latencies_sorted else 0
        p99_latency = latencies_sorted[int(len(latencies_sorted) * 0.99)] if latencies_sorted else 0
        max_latency = max(latencies) if latencies else 0
        
        return BenchmarkResult(
            architecture=architecture,
            test_name=test_name,
            total_logs=log_count,
            total_time_seconds=round(total_time, 4),
            throughput_per_second=round(throughput, 2),
            avg_latency_ms=round(avg_latency, 4),
            median_latency_ms=round(median_latency, 4),
            p95_latency_ms=round(p95_latency, 4),
            p99_latency_ms=round(p99_latency, 4),
            max_latency_ms=round(max_latency, 4),
            initial_memory_mb=round(initial_memory, 2),
            peak_memory_mb=round(final_memory, 2),
            final_memory_mb=round(final_memory, 2),
            memory_increase_mb=round(final_memory - initial_memory, 2)
        )
    
    def benchmark_latency(self, architecture: str, log_count: int = 1000) -> BenchmarkResult:
        """
        延迟测试（专注于延迟指标）
        
        Args:
            architecture: 架构名称
            log_count: 测试日志数量
            
        Returns:
            BenchmarkResult: 测试结果
        """
        return self.benchmark_throughput(architecture, log_count, test_name='latency')
    
    def benchmark_memory(self, architecture: str, log_count: int = 10000) -> BenchmarkResult:
        """
        内存使用测试
        
        Args:
            architecture: 架构名称
            log_count: 测试日志数量
            
        Returns:
            BenchmarkResult: 测试结果
        """
        # 准备测试数据
        config = Configuration(
            log_rate=1000,
            info_ratio=0.7,
            warn_ratio=0.2,
            error_ratio=0.1,
            filter_levels=[LogLevel.INFO, LogLevel.WARN, LogLevel.ERROR],
            output_format='text'
        )
        
        generator = LogGenerator(config)
        test_logs = list(generator.generate(count=log_count))
        
        # 记录初始内存
        initial_memory = self.process.memory_info().rss / 1024 / 1024
        peak_memory = initial_memory
        
        # 运行测试
        latencies = []
        start_time = time.time()
        
        for i, log_text in enumerate(test_logs):
            log_start = time.time()
            self._process_log(architecture, log_text, config)
            log_end = time.time()
            latencies.append((log_end - log_start) * 1000)
            
            # 每100条日志检查一次内存
            if i % 100 == 0:
                current_memory = self.process.memory_info().rss / 1024 / 1024
                peak_memory = max(peak_memory, current_memory)
        
        end_time = time.time()
        
        # 记录最终内存
        final_memory = self.process.memory_info().rss / 1024 / 1024
        peak_memory = max(peak_memory, final_memory)
        
        # 计算指标
        total_time = end_time - start_time
        throughput = log_count / total_time if total_time > 0 else 0
        
        latencies_sorted = sorted(latencies)
        avg_latency = statistics.mean(latencies) if latencies else 0
        median_latency = statistics.median(latencies) if latencies else 0
        p95_latency = latencies_sorted[int(len(latencies_sorted) * 0.95)] if latencies_sorted else 0
        p99_latency = latencies_sorted[int(len(latencies_sorted) * 0.99)] if latencies_sorted else 0
        max_latency = max(latencies) if latencies else 0
        
        return BenchmarkResult(
            architecture=architecture,
            test_name='memory',
            total_logs=log_count,
            total_time_seconds=round(total_time, 4),
            throughput_per_second=round(throughput, 2),
            avg_latency_ms=round(avg_latency, 4),
            median_latency_ms=round(median_latency, 4),
            p95_latency_ms=round(p95_latency, 4),
            p99_latency_ms=round(p99_latency, 4),
            max_latency_ms=round(max_latency, 4),
            initial_memory_mb=round(initial_memory, 2),
            peak_memory_mb=round(peak_memory, 2),
            final_memory_mb=round(final_memory, 2),
            memory_increase_mb=round(peak_memory - initial_memory, 2)
        )
    
    def _process_log(self, architecture: str, log_text: str, config: Configuration):
        """处理单条日志"""
        try:
            if architecture == 'pipe_filter':
                from src.pipe_filter.pipeline import run_pipeline
                stats = Statistics()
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
            pass
    
    def print_summary(self, results: Dict[str, List[BenchmarkResult]]):
        """打印测试摘要"""
        print(f"\n{'='*80}")
        print("性能基准测试摘要")
        print(f"{'='*80}\n")
        
        for arch, arch_results in results.items():
            print(f"\n架构: {arch.upper()}")
            print("-" * 80)
            
            for result in arch_results:
                print(f"\n  测试: {result.test_name}")
                print(f"    吞吐量: {result.throughput_per_second:.2f} logs/sec")
                print(f"    平均延迟: {result.avg_latency_ms:.4f}ms")
                print(f"    P99延迟: {result.p99_latency_ms:.4f}ms")
                print(f"    内存增加: {result.memory_increase_mb:.2f}MB")
    
    def export_results(self, results: Dict[str, List[BenchmarkResult]], filename: str = 'benchmark_results.json'):
        """导出测试结果到JSON文件"""
        import json
        from pathlib import Path
        
        # 转换为可序列化的格式
        export_data = {}
        for arch, arch_results in results.items():
            export_data[arch] = [asdict(r) for r in arch_results]
        
        # 保存到文件
        output_path = Path(__file__).parent.parent.parent / 'docs' / filename
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(export_data, f, indent=2, ensure_ascii=False)
        
        print(f"\n测试结果已导出到: {output_path}")


if __name__ == '__main__':
    benchmark = PerformanceBenchmark()
    results = benchmark.run_all_benchmarks()
    benchmark.print_summary(results)
    benchmark.export_results(results)
