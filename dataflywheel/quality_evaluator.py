from typing import List, Dict, Any, Optional
from abc import ABC, abstractmethod
import re
import json


class QualityMetric(ABC):
    @abstractmethod
    def compute(self, data: Dict[str, Any]) -> float:
        pass

    @abstractmethod
    def get_name(self) -> str:
        pass


class LengthMetric(QualityMetric):
    def __init__(self, min_length: int = 10, max_length: int = 10000):
        self.min_length = min_length
        self.max_length = max_length

    def compute(self, data: Dict[str, Any]) -> float:
        text = self._extract_text(data)
        length = len(text)
        if length < self.min_length:
            return 0.0
        elif length > self.max_length:
            return 0.5
        else:
            return min(1.0, length / 1000)

    def _extract_text(self, data: Dict[str, Any]) -> str:
        texts = []
        for value in data.values():
            if isinstance(value, str):
                texts.append(value)
            elif isinstance(value, dict):
                texts.append(self._extract_text(value))
            elif isinstance(value, list):
                for item in value:
                    if isinstance(item, str):
                        texts.append(item)
                    elif isinstance(item, dict):
                        texts.append(self._extract_text(item))
        return " ".join(texts)

    def get_name(self) -> str:
        return 'length'


class LanguageQualityMetric(QualityMetric):
    def __init__(self):
        self.patterns = {
            'repeated_chars': re.compile(r'(.)\1{4,}'),
            'excessive_punctuation': re.compile(r'[!?.]{4,}'),
            'non_english': re.compile(r'[^a-zA-Z0-9\u4e00-\u9fff\s\.,!?;:()"\'-]'),
        }

    def compute(self, data: Dict[str, Any]) -> float:
        text = self._extract_text(data)
        score = 1.0

        for pattern_name, pattern in self.patterns.items():
            matches = pattern.findall(text)
            if matches:
                score -= min(0.3, len(matches) * 0.1)

        return max(0.0, score)

    def _extract_text(self, data: Dict[str, Any]) -> str:
        texts = []
        for value in data.values():
            if isinstance(value, str):
                texts.append(value)
            elif isinstance(value, dict):
                texts.append(self._extract_text(value))
        return " ".join(texts)

    def get_name(self) -> str:
        return 'language_quality'


class CompletenessMetric(QualityMetric):
    def __init__(self, required_fields: List[str] = None):
        self.required_fields = required_fields or []

    def compute(self, data: Dict[str, Any]) -> float:
        if not self.required_fields:
            return 1.0

        present_fields = sum(1 for field in self.required_fields if field in data and data[field])
        return present_fields / len(self.required_fields)

    def get_name(self) -> str:
        return 'completeness'


class DiversityMetric(QualityMetric):
    def __init__(self):
        self.seen_texts = set()

    def compute(self, data: Dict[str, Any]) -> float:
        text = self._extract_text(data)
        text_hash = hash(text[:200])

        if text_hash in self.seen_texts:
            return 0.3
        else:
            self.seen_texts.add(text_hash)
            return 1.0

    def _extract_text(self, data: Dict[str, Any]) -> str:
        texts = []
        for value in data.values():
            if isinstance(value, str):
                texts.append(value)
            elif isinstance(value, dict):
                texts.append(self._extract_text(value))
        return " ".join(texts)

    def get_name(self) -> str:
        return 'diversity'


class DataQualityEvaluator:
    def __init__(self, metrics: Optional[List[QualityMetric]] = None):
        self.metrics = metrics if metrics else [
            LengthMetric(),
            LanguageQualityMetric(),
            CompletenessMetric(),
            DiversityMetric()
        ]
        self.weights = {metric.get_name(): 0.25 for metric in self.metrics}

    def set_weights(self, weights: Dict[str, float]):
        for name, weight in weights.items():
            if name in self.weights:
                self.weights[name] = weight

    def evaluate(self, data: List[Dict[str, Any]]) -> Dict[str, Any]:
        results = []
        total_scores = {metric.get_name(): 0.0 for metric in self.metrics}

        for item in data:
            item_scores = {}
            for metric in self.metrics:
                score = metric.compute(item)
                item_scores[metric.get_name()] = score
                total_scores[metric.get_name()] += score

            weighted_score = sum(
                item_scores[name] * self.weights.get(name, 0.25)
                for name in item_scores
            )
            item_scores['overall'] = weighted_score
            results.append(item_scores)

        avg_scores = {
            name: total_scores[name] / len(data) if data else 0.0
            for name in total_scores
        }
        avg_scores['overall'] = sum(
            avg_scores[name] * self.weights.get(name, 0.25)
            for name in avg_scores if name != 'overall'
        )

        return {
            'per_item': results,
            'average': avg_scores,
            'total_items': len(data),
            'quality_distribution': self._get_distribution(results)
        }

    def _get_distribution(self, results: List[Dict[str, float]]) -> Dict[str, int]:
        distribution = {'low': 0, 'medium': 0, 'high': 0}
        for item in results:
            score = item.get('overall', 0)
            if score < 0.5:
                distribution['low'] += 1
            elif score < 0.8:
                distribution['medium'] += 1
            else:
                distribution['high'] += 1
        return distribution

    def filter_by_quality(self, data: List[Dict[str, Any]], threshold: float = 0.6) -> List[Dict[str, Any]]:
        results = self.evaluate(data)
        filtered = []
        for item, scores in zip(data, results['per_item']):
            if scores['overall'] >= threshold:
                filtered.append(item)
        return filtered

    def save_evaluation(self, results: Dict[str, Any], file_path: str):
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)


def create_quality_evaluator(required_fields: Optional[List[str]] = None) -> DataQualityEvaluator:
    metrics = [
        LengthMetric(),
        LanguageQualityMetric(),
        CompletenessMetric(required_fields=required_fields),
        DiversityMetric()
    ]
    return DataQualityEvaluator(metrics=metrics)
