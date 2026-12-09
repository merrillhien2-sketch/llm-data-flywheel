import pytest

from dataflywheel.quality_evaluator import DataQualityEvaluator, QualityMetric


class ItemScoreMetric(QualityMetric):
    def __init__(self, name):
        self.name = name

    def compute(self, data):
        return float(data["score"])

    def get_name(self):
        return self.name


def make_score_evaluator():
    metrics = [ItemScoreMetric(name) for name in ("a", "b", "c", "d")]
    return DataQualityEvaluator(metrics=metrics)


def test_per_item_structure_and_average():
    evaluator = DataQualityEvaluator()
    result = evaluator.evaluate([{"user": "hello there friend", "assistant": "hi"}])

    assert set(result) == {"per_item", "average", "total_items", "quality_distribution"}
    assert result["total_items"] == 1
    item = result["per_item"][0]
    assert set(item) == {"length", "language_quality", "completeness", "diversity", "overall"}
    assert result["average"]["overall"] == pytest.approx(item["overall"])
    assert result["average"]["length"] == pytest.approx(item["length"])


def test_quality_distribution():
    evaluator = make_score_evaluator()
    result = evaluator.evaluate([
        {"score": 0.2},
        {"score": 0.6},
        {"score": 0.9},
    ])

    assert result["quality_distribution"] == {"low": 1, "medium": 1, "high": 1}
    assert [item["overall"] for item in result["per_item"]] == pytest.approx([0.2, 0.6, 0.9])


def test_filter_by_quality():
    evaluator = make_score_evaluator()
    data = [
        {"id": 1, "score": 0.4},
        {"id": 2, "score": 0.6},
        {"id": 3, "score": 0.9},
    ]
    assert [item["id"] for item in evaluator.filter_by_quality(data, threshold=0.6)] == [2, 3]


def test_set_weights():
    evaluator = DataQualityEvaluator()
    evaluator.set_weights({
        "length": 0.7,
        "language_quality": 0.1,
        "completeness": 0.1,
        "diversity": 0.1,
    })
    assert evaluator.weights == {
        "length": 0.7,
        "language_quality": 0.1,
        "completeness": 0.1,
        "diversity": 0.1,
    }

    result = evaluator.evaluate([{"user": "x" * 1000, "assistant": "y" * 1000}])
    item = result["per_item"][0]
    expected = (
        item["length"] * 0.7
        + item["language_quality"] * 0.1
        + item["completeness"] * 0.1
        + item["diversity"] * 0.1
    )
    assert item["overall"] == pytest.approx(expected)
    assert sum(evaluator.weights.values()) == pytest.approx(1.0)
