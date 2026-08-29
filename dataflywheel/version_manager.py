from typing import List, Dict, Any, Optional
import os
import json
import subprocess
from datetime import datetime


class VersionManager:
    def __init__(self, data_dir: str = "data", version_file: str = "versions.json"):
        self.data_dir = data_dir
        self.version_file = os.path.join(data_dir, version_file)
        self.versions: List[Dict[str, Any]] = []
        self._init_dir()
        self._load_versions()

    def _init_dir(self):
        os.makedirs(self.data_dir, exist_ok=True)

    def _load_versions(self):
        if os.path.exists(self.version_file):
            try:
                with open(self.version_file, 'r', encoding='utf-8') as f:
                    self.versions = json.load(f)
            except json.JSONDecodeError:
                self.versions = []

    def _save_versions(self):
        with open(self.version_file, 'w', encoding='utf-8') as f:
            json.dump(self.versions, f, indent=2, ensure_ascii=False)

    def create_version(self, data: List[Dict[str, Any]], version_name: str, description: str = "") -> str:
        version_id = f"v{len(self.versions) + 1}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        version_dir = os.path.join(self.data_dir, version_id)
        os.makedirs(version_dir, exist_ok=True)

        data_file = os.path.join(version_dir, "data.json")
        with open(data_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

        version_info = {
            "id": version_id,
            "name": version_name,
            "description": description,
            "created_at": datetime.now().isoformat(),
            "data_path": data_file,
            "num_samples": len(data),
            "parent_version": None
        }

        self.versions.append(version_info)
        self._save_versions()

        return version_id

    def create_version_from_parent(self, parent_version_id: str, data: List[Dict[str, Any]], version_name: str, description: str = "") -> str:
        version_id = f"v{len(self.versions) + 1}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        version_dir = os.path.join(self.data_dir, version_id)
        os.makedirs(version_dir, exist_ok=True)

        data_file = os.path.join(version_dir, "data.json")
        with open(data_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

        version_info = {
            "id": version_id,
            "name": version_name,
            "description": description,
            "created_at": datetime.now().isoformat(),
            "data_path": data_file,
            "num_samples": len(data),
            "parent_version": parent_version_id
        }

        self.versions.append(version_info)
        self._save_versions()

        return version_id

    def load_version(self, version_id: str) -> Optional[List[Dict[str, Any]]]:
        version = self.get_version_info(version_id)
        if version and os.path.exists(version["data_path"]):
            with open(version["data_path"], 'r', encoding='utf-8') as f:
                return json.load(f)
        return None

    def get_version_info(self, version_id: str) -> Optional[Dict[str, Any]]:
        for version in self.versions:
            if version["id"] == version_id:
                return version
        return None

    def list_versions(self) -> List[Dict[str, Any]]:
        return self.versions

    def delete_version(self, version_id: str) -> bool:
        version = self.get_version_info(version_id)
        if version:
            if os.path.exists(version["data_path"]):
                os.remove(version["data_path"])
            version_dir = os.path.dirname(version["data_path"])
            if os.path.exists(version_dir):
                os.rmdir(version_dir)
            self.versions = [v for v in self.versions if v["id"] != version_id]
            self._save_versions()
            return True
        return False

    def compare_versions(self, version_id1: str, version_id2: str) -> Dict[str, Any]:
        data1 = self.load_version(version_id1)
        data2 = self.load_version(version_id2)

        if not data1 or not data2:
            return {"error": "One or both versions not found"}

        return {
            "version1": {
                "id": version_id1,
                "num_samples": len(data1)
            },
            "version2": {
                "id": version_id2,
                "num_samples": len(data2)
            },
            "diff": {
                "added": len(data2) - len(data1),
                "percentage_change": ((len(data2) - len(data1)) / max(len(data1), 1)) * 100
            }
        }

    def get_latest_version(self) -> Optional[Dict[str, Any]]:
        if self.versions:
            return self.versions[-1]
        return None

    def tag_version(self, version_id: str, tag: str):
        version = self.get_version_info(version_id)
        if version:
            if "tags" not in version:
                version["tags"] = []
            if tag not in version["tags"]:
                version["tags"].append(tag)
            self._save_versions()

    def get_versions_by_tag(self, tag: str) -> List[Dict[str, Any]]:
        return [v for v in self.versions if "tags" in v and tag in v["tags"]]


def create_version_manager(data_dir: str = "data") -> VersionManager:
    return VersionManager(data_dir=data_dir)
