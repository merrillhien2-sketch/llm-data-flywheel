import sys
import tempfile

import dataflywheel
from dataflywheel import (
    DataCleaner,
    DataQualityEvaluator,
    VersionManager,
    create_flywheel,
    create_pipeline,
)


def check_import():
    assert callable(create_flywheel)
    assert callable(create_pipeline)
    assert dataflywheel.__version__ == "0.1.0"
    return "create_flywheel 与 create_pipeline 可导入"


def check_clean():
    cleaner = DataCleaner()
    cleaned = cleaner.clean([{"text": "  <p>Hello，   world</p>  "}, {"text": "  "}])
    assert cleaned[0]["text"] == "Hello, world"
    assert len(cleaner.filter_empty(cleaned)) == 1
    return "空白、HTML、标点、空记录"


def check_evaluate():
    evaluator = DataQualityEvaluator()
    result = evaluator.evaluate([{"user": "hello there", "assistant": "hi"}])
    assert result["total_items"] == 1
    assert set(result["per_item"][0]) == {
        "length",
        "language_quality",
        "completeness",
        "diversity",
        "overall",
    }
    assert 0.0 <= result["average"]["overall"] <= 1.0
    return f"overall={result['average']['overall']:.4f}"


def check_version():
    with tempfile.TemporaryDirectory() as data_dir:
        manager = VersionManager(data_dir=data_dir)
        version_id = manager.create_version([{"a": 1}], "selfcheck")
        manager.tag_version(version_id, "smoke")
        assert manager.load_version(version_id) == [{"a": 1}]
        assert [v["id"] for v in manager.get_versions_by_tag("smoke")] == [version_id]
        return version_id


CHECKS = [
    ("包导入", check_import),
    ("清洗", check_clean),
    ("质量评分", check_evaluate),
    ("版本管理", check_version),
]


def main():
    passed = 0
    for index, (name, func) in enumerate(CHECKS, 1):
        try:
            detail = func()
        except Exception as exc:
            print(f"[{index}/{len(CHECKS)}] {name} FAIL: {exc}")
            continue
        passed += 1
        print(f"[{index}/{len(CHECKS)}] {name} PASS: {detail}")

    failed = len(CHECKS) - passed
    print(f"总计 {len(CHECKS)} 项，{passed} 项 PASS，{failed} 项 FAIL")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
