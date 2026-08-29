# DataFlywheel - Synthetic Data Generation Pipeline

A comprehensive data flywheel tool for synthetic data generation, quality evaluation, and version management.

## Features

- **Synthetic Data Generation**: Generate conversations, instructions, trajectories, and preference pairs
- **Data Cleaning**: Remove duplicates, fix formatting, normalize text
- **Quality Evaluation**: Multi-dimensional quality metrics (length, language quality, completeness, diversity)
- **Version Management**: Track data versions with parent-child relationships
- **Flywheel Pipeline**: Automated data generation → cleaning → evaluation → filtering → versioning
- **CLI Support**: Command-line interface for easy integration

## Installation

```bash
pip install git+https://github.com/yourusername/dataflywheel.git
```

Or install from source:

```bash
git clone https://github.com/yourusername/dataflywheel.git
cd dataflywheel
pip install -e .
```

## Quick Start

```python
from dataflywheel import create_flywheel

flywheel = create_flywheel()

config = {
    "generate": {
        "type": "conversations",
        "topics": ["machine learning", "deep learning"],
        "num_samples": 10
    },
    "clean": {},
    "evaluate": {"required_fields": ["user", "assistant"]},
    "filter": {"quality_threshold": 0.6},
    "version": {"name": "ml_conversations_v1"},
    "save": "output.json"
}

results = flywheel.run(config, num_iterations=3)
```

## Usage

### Using CLI

```bash
dataflywheel --generate --type conversations --topics "machine learning,deep learning" --num-samples 10 --clean --evaluate --filter --threshold 0.6 --version --version-name "ml_data" --save output.json
```

### Data Types

- `conversations`: User-assistant conversation pairs
- `instructions`: Instruction-following examples
- `trajectories`: Step-by-step task trajectories
- `preference_pairs`: Chosen/rejected response pairs for RLHF

### Quality Metrics

- `length`: Text length validation
- `language_quality`: Language quality checks
- `completeness`: Required fields check
- `diversity`: Duplicate detection

## Project Structure

```
dataflywheel/
├── __init__.py
├── synthetic_generator.py  # Synthetic data generation
├── quality_evaluator.py    # Data quality evaluation
├── version_manager.py      # Version control
├── data_cleaner.py         # Data cleaning
├── pipeline.py             # Pipeline orchestration
└── cli.py                  # Command-line interface
```

## License

MIT License
