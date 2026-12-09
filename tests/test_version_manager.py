import json

import pytest

from dataflywheel.version_manager import VersionManager


def test_create_version(tmp_path):
    manager = VersionManager(data_dir=str(tmp_path))
    data = [{"a": 1}, {"a": 2}]

    version_id = manager.create_version(data, "first", "initial version")
    info = manager.get_version_info(version_id)

    assert info["name"] == "first"
    assert info["description"] == "initial version"
    assert info["num_samples"] == 2
    assert info["parent_version"] is None
    assert (tmp_path / "versions.json").exists()
    data_path = info["data_path"]
    with open(data_path, encoding="utf-8") as handle:
        assert json.load(handle) == data
    assert manager.load_version(version_id) == data


def test_create_version_from_parent_and_list(tmp_path):
    manager = VersionManager(data_dir=str(tmp_path))
    parent_id = manager.create_version([{"a": 1}], "parent")
    child_id = manager.create_version_from_parent(parent_id, [{"a": 1}, {"a": 2}], "child")

    assert manager.get_version_info(child_id)["parent_version"] == parent_id
    assert [version["id"] for version in manager.list_versions()] == [parent_id, child_id]
    assert manager.get_latest_version()["id"] == child_id


def test_tag_and_query(tmp_path):
    manager = VersionManager(data_dir=str(tmp_path))
    first_id = manager.create_version([{"a": 1}], "first")
    manager.create_version([{"a": 2}], "second")

    manager.tag_version(first_id, "release")
    manager.tag_version(first_id, "release")

    tagged = manager.get_versions_by_tag("release")
    assert [version["id"] for version in tagged] == [first_id]
    assert manager.get_versions_by_tag("missing") == []


def test_compare_versions(tmp_path):
    manager = VersionManager(data_dir=str(tmp_path))
    first_id = manager.create_version([{"a": 1}], "first")
    second_id = manager.create_version([{"a": 1}, {"a": 2}, {"a": 3}], "second")

    result = manager.compare_versions(first_id, second_id)

    assert result["version1"]["num_samples"] == 1
    assert result["version2"]["num_samples"] == 3
    assert result["diff"]["added"] == 2
    assert result["diff"]["percentage_change"] == pytest.approx(200.0)
    assert manager.compare_versions(first_id, "missing") == {
        "error": "One or both versions not found"
    }


def test_versions_persist(tmp_path):
    manager = VersionManager(data_dir=str(tmp_path))
    version_id = manager.create_version([{"a": 1}], "first")

    reloaded = VersionManager(data_dir=str(tmp_path))

    assert [version["id"] for version in reloaded.list_versions()] == [version_id]
    assert reloaded.load_version(version_id) == [{"a": 1}]
