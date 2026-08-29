from typing import List, Dict, Any, Optional
import re
import json


class DataCleaner:
    def __init__(self):
        self.cleaning_rules = [
            self._remove_extra_whitespace,
            self._fix_unicode_errors,
            self._remove_html_tags,
            self._normalize_punctuation,
        ]

    def clean(self, data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        cleaned_data = []
        for item in data:
            cleaned_item = self._clean_item(item)
            cleaned_data.append(cleaned_item)
        return cleaned_data

    def _clean_item(self, item: Dict[str, Any]) -> Dict[str, Any]:
        cleaned = {}
        for key, value in item.items():
            if isinstance(value, str):
                for rule in self.cleaning_rules:
                    value = rule(value)
                cleaned[key] = value
            elif isinstance(value, dict):
                cleaned[key] = self._clean_item(value)
            elif isinstance(value, list):
                cleaned[key] = [self._clean_item(i) if isinstance(i, dict) else i for i in value]
            else:
                cleaned[key] = value
        return cleaned

    def _remove_extra_whitespace(self, text: str) -> str:
        text = re.sub(r'\s+', ' ', text)
        return text.strip()

    def _fix_unicode_errors(self, text: str) -> str:
        return text.encode('utf-8', errors='replace').decode('utf-8')

    def _remove_html_tags(self, text: str) -> str:
        return re.sub(r'<[^>]+>', '', text)

    def _normalize_punctuation(self, text: str) -> str:
        text = text.replace('，', ',')
        text = text.replace('。', '.')
        text = text.replace('！', '!')
        text = text.replace('？', '?')
        text = text.replace('：', ':')
        text = text.replace('；', ';')
        return text

    def filter_empty(self, data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        return [item for item in data if self._is_non_empty(item)]

    def _is_non_empty(self, item: Dict[str, Any]) -> bool:
        for value in item.values():
            if isinstance(value, str) and value.strip():
                return True
            elif isinstance(value, dict) and self._is_non_empty(value):
                return True
            elif isinstance(value, list) and any(self._is_non_empty(i) if isinstance(i, dict) else bool(i) for i in value):
                return True
        return False

    def remove_duplicates(self, data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        seen = set()
        unique_data = []
        for item in data:
            item_str = json.dumps(item, sort_keys=True)
            if item_str not in seen:
                seen.add(item_str)
                unique_data.append(item)
        return unique_data

    def truncate_long_texts(self, data: List[Dict[str, Any]], max_length: int = 10000) -> List[Dict[str, Any]]:
        return [self._truncate_item(item, max_length) for item in data]

    def _truncate_item(self, item: Dict[str, Any], max_length: int) -> Dict[str, Any]:
        truncated = {}
        for key, value in item.items():
            if isinstance(value, str):
                truncated[key] = value[:max_length]
            elif isinstance(value, dict):
                truncated[key] = self._truncate_item(value, max_length)
            elif isinstance(value, list):
                truncated[key] = [self._truncate_item(i, max_length) if isinstance(i, dict) else i for i in value]
            else:
                truncated[key] = value
        return truncated

    def validate_format(self, data: List[Dict[str, Any]], required_fields: List[str]) -> List[Dict[str, Any]]:
        valid = []
        for item in data:
            if all(field in item for field in required_fields):
                valid.append(item)
        return valid


def create_data_cleaner() -> DataCleaner:
    return DataCleaner()
