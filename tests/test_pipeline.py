import json

from dataflywheel.pipeline import DataPipeline
from dataflywheel.synthetic_generator import SyntheticDataGenerator, SyntheticGenerator
from dataflywheel.version_manager import VersionManager


class StubLLM(SyntheticGenerator):
    def generate(self, prompt, num_samples=1):
        return ["[]"] * num_samples

    def batch_generate(self, prompts):
        return ["[]" for _ in prompts]


SAMPLES = [
    {"user": "How do I reset my password?", "assistant": "Use the reset link on the login page."},
    {"user": "How do I reset my password?", "assistant": "Use the reset link on the login page."},
    {"user": "", "assistant": ""},
    {"user": "  What are your   <b>hours</b>?  ", "assistant": "Nine to five on weekdays."},
]


def test_pipeline_runs_each_step(tmp_path, monkeypatch):
    pipeline = DataPipeline(
        generator=SyntheticDataGenerator(generator=StubLLM()),
        version_manager=VersionManager(data_dir=str(tmp_path / "versions")),
    )
    monkeypatch.setattr(
        pipeline,
        "_generate_data",
        lambda config: [dict(item) for item in SAMPLES],
    )
    save_path = tmp_path / "out.json"

    results = pipeline.run({
        "generate": {"type": "conversations", "topics": ["demo"], "num_samples": 4},
        "clean": {"truncate_length": 10000},
        "evaluate": {"required_fields": []},
        "filter": {"quality_threshold": 0.5},
        "save": str(save_path),
    })

    assert results["generated_count"] == 4
    assert results["cleaned_count"] == 2
    assert results["evaluation"]["total_items"] == 2
    assert results["evaluation"]["quality_distribution"] == {"low": 0, "medium": 2, "high": 0}
    assert results["filtered_count"] == 2
    assert results["final_count"] == 2
    assert results["saved_path"] == str(save_path)
    assert save_path.exists()

    saved = json.loads(save_path.read_text(encoding="utf-8"))
    assert saved == [
        {"user": "How do I reset my password?", "assistant": "Use the reset link on the login page."},
        {"user": "What are your hours?", "assistant": "Nine to five on weekdays."},
    ]
