from typing import List, Dict, Any, Optional, Callable
from .synthetic_generator import SyntheticDataGenerator
from .quality_evaluator import DataQualityEvaluator
from .version_manager import VersionManager
from .data_cleaner import DataCleaner


class DataPipeline:
    def __init__(self,
                 generator: Optional[SyntheticDataGenerator] = None,
                 cleaner: Optional[DataCleaner] = None,
                 evaluator: Optional[DataQualityEvaluator] = None,
                 version_manager: Optional[VersionManager] = None):
        self.generator = generator if generator else SyntheticDataGenerator()
        self.cleaner = cleaner if cleaner else DataCleaner()
        self.evaluator = evaluator if evaluator else DataQualityEvaluator()
        self.version_manager = version_manager if version_manager else VersionManager()
        self.pipeline_steps: List[Dict[str, Callable]] = []

    def add_step(self, name: str, func: Callable):
        self.pipeline_steps.append({"name": name, "func": func})

    def run(self, config: Dict[str, Any]) -> Dict[str, Any]:
        results = {}
        data: List[Dict[str, Any]] = []

        print("Starting data pipeline...")

        if config.get("generate"):
            print("Step: Generating synthetic data")
            data = self._generate_data(config["generate"])
            results["generated_count"] = len(data)
            print(f"Generated {len(data)} samples")

        if config.get("clean") is not None and data:
            print("Step: Cleaning data")
            data = self.cleaner.clean(data)
            data = self.cleaner.filter_empty(data)
            data = self.cleaner.remove_duplicates(data)
            if config["clean"].get("truncate_length"):
                data = self.cleaner.truncate_long_texts(data, config["clean"]["truncate_length"])
            results["cleaned_count"] = len(data)
            print(f"Cleaned to {len(data)} samples")

        if config.get("evaluate") and data:
            print("Step: Evaluating data quality")
            required_fields = config["evaluate"].get("required_fields")
            if required_fields:
                data = self.cleaner.validate_format(data, required_fields)
            evaluation = self.evaluator.evaluate(data)
            results["evaluation"] = evaluation
            print(f"Overall quality score: {evaluation['average']['overall']:.4f}")

        if config.get("filter") and data:
            threshold = config["filter"].get("quality_threshold", 0.6)
            print(f"Step: Filtering data (quality threshold: {threshold})")
            data = self.evaluator.filter_by_quality(data, threshold)
            results["filtered_count"] = len(data)
            print(f"Filtered to {len(data)} samples")

        if config.get("version") and data:
            print("Step: Creating version")
            version_id = self.version_manager.create_version(
                data,
                config["version"].get("name", "untitled"),
                config["version"].get("description", "")
            )
            results["version_id"] = version_id
            print(f"Created version: {version_id}")

        if config.get("save") and data:
            print(f"Step: Saving to {config['save']}")
            self.generator.save_data(data, config["save"])
            results["saved_path"] = config["save"]

        results["final_count"] = len(data)
        print(f"Pipeline completed. Final dataset size: {len(data)}")

        return results

    def _generate_data(self, generate_config: Dict[str, Any]) -> List[Dict[str, Any]]:
        data_type = generate_config.get("type", "conversations")
        topics = generate_config.get("topics", ["general knowledge"])
        num_samples = generate_config.get("num_samples", 10)

        if data_type == "conversations":
            return self.generator.generate_conversations(topics, num_samples)
        elif data_type == "instructions":
            return self.generator.generate_instructions(topics, num_samples)
        elif data_type == "trajectories":
            num_steps = generate_config.get("num_steps", 5)
            return self.generator.generate_trajectories(topics, num_steps)
        elif data_type == "preference_pairs":
            num_pairs = generate_config.get("num_pairs", 5)
            return self.generator.generate_preference_pairs(topics, num_pairs)
        else:
            return self.generator.generate_conversations(topics, num_samples)


class FlywheelPipeline:
    def __init__(self, pipeline: Optional[DataPipeline] = None):
        self.pipeline = pipeline if pipeline else DataPipeline()
        self.iterations = 0

    def run_iteration(self, config: Dict[str, Any]) -> Dict[str, Any]:
        self.iterations += 1
        print(f"\n=== Flywheel Iteration {self.iterations} ===")
        return self.pipeline.run(config)

    def run(self, config: Dict[str, Any], num_iterations: int = 3) -> List[Dict[str, Any]]:
        all_results = []
        for _ in range(num_iterations):
            results = self.run_iteration(config)
            all_results.append(results)
            if results.get("final_count", 0) == 0:
                print("No data generated, stopping flywheel")
                break
        return all_results


def create_pipeline() -> DataPipeline:
    return DataPipeline()


def create_flywheel() -> FlywheelPipeline:
    return FlywheelPipeline()
