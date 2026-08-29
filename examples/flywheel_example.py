from dataflywheel import create_flywheel


def main():
    flywheel = create_flywheel()

    config = {
        "generate": {
            "type": "conversations",
            "topics": ["machine learning", "deep learning", "natural language processing"],
            "num_samples": 5
        },
        "clean": {},
        "evaluate": {
            "required_fields": ["user", "assistant"]
        },
        "filter": {
            "quality_threshold": 0.6
        },
        "version": {
            "name": "ml_conversations_v1",
            "description": "Machine learning conversation samples"
        },
        "save": "ml_conversations.json"
    }

    print("Starting data flywheel pipeline...")
    results = flywheel.run(config, num_iterations=2)

    print("\n=== Flywheel Results ===")
    for i, result in enumerate(results, 1):
        print(f"\nIteration {i}:")
        print(f"  Generated: {result.get('generated_count', 0)}")
        print(f"  Cleaned: {result.get('cleaned_count', 0)}")
        print(f"  Final: {result.get('final_count', 0)}")
        if result.get('evaluation'):
            print(f"  Quality Score: {result['evaluation']['average']['overall']:.4f}")


if __name__ == "__main__":
    main()
