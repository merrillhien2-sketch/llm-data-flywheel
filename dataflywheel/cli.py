import argparse
import json
from .pipeline import create_pipeline, create_flywheel


def main():
    parser = argparse.ArgumentParser(description="DataFlywheel - Synthetic Data Generation Pipeline")
    parser.add_argument("--generate", action="store_true", help="Generate synthetic data")
    parser.add_argument("--type", type=str, default="conversations", help="Data type: conversations, instructions, trajectories, preference_pairs")
    parser.add_argument("--topics", type=str, default="general knowledge", help="Comma-separated topics")
    parser.add_argument("--num-samples", type=int, default=10, help="Number of samples to generate")
    parser.add_argument("--clean", action="store_true", help="Clean generated data")
    parser.add_argument("--evaluate", action="store_true", help="Evaluate data quality")
    parser.add_argument("--filter", action="store_true", help="Filter by quality threshold")
    parser.add_argument("--threshold", type=float, default=0.6, help="Quality threshold for filtering")
    parser.add_argument("--version", action="store_true", help="Create a version")
    parser.add_argument("--version-name", type=str, default="untitled", help="Version name")
    parser.add_argument("--save", type=str, help="Save data to file")
    parser.add_argument("--flywheel", action="store_true", help="Run flywheel pipeline")
    parser.add_argument("--iterations", type=int, default=3, help="Number of flywheel iterations")

    args = parser.parse_args()

    config = {}

    if args.generate:
        config["generate"] = {
            "type": args.type,
            "topics": [t.strip() for t in args.topics.split(",")],
            "num_samples": args.num_samples
        }

    if args.clean:
        config["clean"] = {}

    if args.evaluate:
        config["evaluate"] = {}

    if args.filter:
        config["filter"] = {
            "quality_threshold": args.threshold
        }

    if args.version:
        config["version"] = {
            "name": args.version_name
        }

    if args.save:
        config["save"] = args.save

    if not config:
        parser.print_help()
        return

    if args.flywheel:
        pipeline = create_flywheel()
        results = pipeline.run(config, num_iterations=args.iterations)
    else:
        pipeline = create_pipeline()
        results = pipeline.run(config)

    print("\n=== Results ===")
    print(json.dumps(results, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
