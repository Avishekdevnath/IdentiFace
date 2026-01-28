#!/usr/bin/env python3
"""
Face Recognition System Benchmark Script
Phase 3: Performance & Latency Measurement
"""

import os
import sys
import glob
import argparse
from pathlib import Path

# Add app to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.profiling.latency import PerformanceProfiler
from app.core.recognizer import FaceRecognizer
from app.storage.repository import FaceRecognitionRepository

def find_test_images(base_path: str, max_images: int = 10) -> list:
    """Find test images in the given directory."""
    image_extensions = ['*.jpg', '*.jpeg', '*.png', '*.bmp']
    test_images = []

    for ext in image_extensions:
        pattern = os.path.join(base_path, '**', ext)
        test_images.extend(glob.glob(pattern, recursive=True))

    # Limit number of test images
    return test_images[:max_images]

def run_benchmark(test_image_dir: str, num_runs: int = 5, output_file: str = None):
    """Run comprehensive system benchmark."""

    print("🔬 IdentiFace Performance Benchmark")
    print("=" * 50)

    # Find test images
    test_images = find_test_images(test_image_dir)
    if not test_images:
        print(f"❌ No test images found in {test_image_dir}")
        return

    print(f"📁 Found {len(test_images)} test images")
    print(f"🔄 Running {num_runs} iterations per image")
    print(f"📊 Total operations: {len(test_images) * num_runs}")
    print()

    # Initialize profiler
    profiler = PerformanceProfiler()

    # Run benchmark
    results = profiler.benchmark_system(test_images, num_runs)

    # Save results
    if output_file:
        saved_file = profiler.save_benchmark_results(output_file)
        print(f"💾 Results saved to: {saved_file}")

    # Print summary
    profiler.print_summary()

    # Performance insights
    print("\n🎯 Scaling Analysis:")
    total_stats = results['performance_stats'].get('total_recognition', {})
    if total_stats.get('count', 0) > 0:
        avg_latency = total_stats['mean_ms']
        print(f"  📏 Average latency: {avg_latency:.1f}ms")
        # Estimate scaling
        if avg_latency < 50:
            scale_estimate = "10,000+ identities"
        elif avg_latency < 100:
            scale_estimate = "5,000+ identities"
        elif avg_latency < 200:
            scale_estimate = "1,000+ identities"
        else:
            scale_estimate = "500+ identities"

        print(f"📈 Estimated scaling capacity: {scale_estimate}")

    return results

def main():
    parser = argparse.ArgumentParser(description="Benchmark IdentiFace performance")
    parser.add_argument('--images', '-i', required=True,
                       help='Directory containing test images')
    parser.add_argument('--runs', '-r', type=int, default=5,
                       help='Number of runs per image (default: 5)')
    parser.add_argument('--output', '-o',
                       help='Output file for results (optional)')

    args = parser.parse_args()

    if not os.path.exists(args.images):
        print(f"❌ Test image directory does not exist: {args.images}")
        return 1

    try:
        run_benchmark(args.images, args.runs, args.output)
        return 0
    except Exception as e:
        print(f"❌ Benchmark failed: {str(e)}")
        return 1

if __name__ == "__main__":
    sys.exit(main())