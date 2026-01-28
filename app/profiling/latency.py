import time
import statistics
from functools import wraps
from typing import Dict, List
import psutil
import torch
from ..config.settings import DATA_DIR
import os

class PerformanceProfiler:
    """
    Comprehensive performance profiling for face recognition system.
    Measures latency, CPU/GPU usage, and provides benchmarking capabilities.
    """

    def __init__(self):
        self.metrics: Dict[str, List[float]] = {
            'face_detection': [],
            'face_embedding': [],
            'face_matching': [],
            'total_recognition': []
        }
        self.benchmark_results = {}

    def timing_decorator(self, operation_name: str):
        """Decorator to measure execution time of functions."""
        def decorator(func):
            @wraps(func)
            def wrapper(*args, **kwargs):
                start_time = time.perf_counter()
                result = func(*args, **kwargs)
                end_time = time.perf_counter()

                latency_ms = (end_time - start_time) * 1000
                self.metrics[operation_name].append(latency_ms)

                return result
            return wrapper
        return decorator

    def measure_face_detection(self, detector, image_path: str):
        """Measure face detection latency."""
        with self._timer_context('face_detection'):
            return detector.detect(image_path)

    def measure_face_embedding(self, embedder, face_image):
        """Measure face embedding latency."""
        with self._timer_context('face_embedding'):
            return embedder.embed(face_image)

    def measure_face_matching(self, matcher, embedding):
        """Measure face matching latency."""
        with self._timer_context('face_matching'):
            return matcher.match(embedding)

    def measure_total_recognition(self, recognizer, image_path: str):
        """Measure total recognition pipeline latency."""
        with self._timer_context('total_recognition'):
            return recognizer.recognize(image_path)

    def _timer_context(self, operation_name: str):
        """Context manager for timing operations."""
        class TimerContext:
            def __init__(self, profiler, op_name):
                self.profiler = profiler
                self.op_name = op_name

            def __enter__(self):
                self.start_time = time.perf_counter()
                return self

            def __exit__(self, exc_type, exc_val, exc_tb):
                end_time = time.perf_counter()
                latency_ms = (end_time - self.start_time) * 1000
                self.profiler.metrics[self.op_name].append(latency_ms)

        return TimerContext(self, operation_name)

    def get_statistics(self) -> Dict[str, Dict[str, float]]:
        """Get comprehensive statistics for all measured operations."""
        stats = {}

        for operation, latencies in self.metrics.items():
            if latencies:
                stats[operation] = {
                    'count': len(latencies),
                    'mean_ms': statistics.mean(latencies),
                    'median_ms': statistics.median(latencies),
                    'min_ms': min(latencies),
                    'max_ms': max(latencies),
                    'p95_ms': statistics.quantiles(latencies, n=20)[18] if len(latencies) >= 20 else max(latencies),
                    'std_dev_ms': statistics.stdev(latencies) if len(latencies) > 1 else 0
                }
            else:
                stats[operation] = {'count': 0}

        return stats

    def benchmark_system(self, test_images: List[str], num_runs: int = 10) -> Dict:
        """
        Comprehensive system benchmarking.

        Args:
            test_images: List of image paths to test
            num_runs: Number of runs per image

        Returns:
            Benchmark results dictionary
        """
        from ..core.recognizer import FaceRecognizer
        from ..storage.repository import FaceRecognitionRepository

        repository = FaceRecognitionRepository()
        recognizer = FaceRecognizer(repository)

        print(f"Starting system benchmark with {len(test_images)} images, {num_runs} runs each...")

        # Warm up
        for img in test_images[:min(3, len(test_images))]:
            recognizer.recognize(img)

        # Benchmark
        total_start = time.time()

        for i, image_path in enumerate(test_images):
            print(f"Benchmarking image {i+1}/{len(test_images)}: {os.path.basename(image_path)}")

            for run in range(num_runs):
                result = self.measure_total_recognition(recognizer, image_path)
                if not result.success:
                    print(f"  Warning: Recognition failed for {image_path}")

        total_time = time.time() - total_start

        # System info
        system_info = self._get_system_info()

        # Results
        results = {
            'timestamp': time.strftime('%Y-%m-%d %H:%M:%S'),
            'system_info': system_info,
            'benchmark_config': {
                'num_images': len(test_images),
                'runs_per_image': num_runs,
                'total_runs': len(test_images) * num_runs
            },
            'total_benchmark_time_seconds': total_time,
            'performance_stats': self.get_statistics()
        }

        self.benchmark_results = results
        return results

    def _get_system_info(self) -> Dict:
        """Get system information for benchmarking context."""
        info = {
            'cpu_count': psutil.cpu_count(),
            'cpu_percent': psutil.cpu_percent(interval=1),
            'memory_total_gb': psutil.virtual_memory().total / (1024**3),
            'memory_available_gb': psutil.virtual_memory().available / (1024**3),
            'gpu_available': torch.cuda.is_available()
        }

        if torch.cuda.is_available():
            info['gpu_name'] = torch.cuda.get_device_name(0)
            info['gpu_memory_total_gb'] = torch.cuda.get_device_properties(0).total_memory / (1024**3)

        return info

    def save_benchmark_results(self, filename: str = None):
        """Save benchmark results to file."""
        if not filename:
            timestamp = time.strftime('%Y%m%d_%H%M%S')
            filename = f'benchmark_results_{timestamp}.json'

        filepath = os.path.join(DATA_DIR, filename)

        import json
        with open(filepath, 'w') as f:
            json.dump(self.benchmark_results, f, indent=2, default=str)

        print(f"Benchmark results saved to {filepath}")
        return filepath

    def print_summary(self):
        """Print a human-readable performance summary."""
        stats = self.get_statistics()

        print("\n" + "="*60)
        print("FACE RECOGNITION PERFORMANCE SUMMARY")
        print("="*60)

        for operation, data in stats.items():
            if data['count'] > 0:
                print(f"\n{operation.replace('_', ' ').title()}:")
                print(f"  Samples: {data['count']}")
                print(".1f")
                print(".1f")
                print(".1f")
                if data['count'] > 1:
                    print(".1f")

        # System recommendations
        total_latency = stats.get('total_recognition', {}).get('mean_ms', 0)
        if total_latency > 0:
            print("\n💡 Performance Insights:")
            if total_latency < 100:
                print("  ✅ Excellent performance (< 100ms)")
            elif total_latency < 500:
                print("  ✅ Good performance (< 500ms)")
            else:
                print("  ⚠️ Consider optimization for production use")

            if torch.cuda.is_available():
                print("  🎮 GPU acceleration available")
            else:
                print("  💻 Running on CPU - consider GPU for better performance")

        print("="*60)