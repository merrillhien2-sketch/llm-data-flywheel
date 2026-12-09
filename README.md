# DataFlywheel

用 LLM 批量造对话、指令、轨迹和偏好对，再用固定规则清洗、打分、过滤，最后按版本号存进 `data/` 目录。要给 SFT 或 DPO 准备语料，又不想为每一批数据另写清洗脚本的人可以直接跑这条流水线。

## 怎么跑

```
git clone https://github.com/merrillhien2-sketch/llm-data-flywheel.git
cd llm-data-flywheel
python -m pip install -e .
dataflywheel --generate --type conversations --topics "machine learning,deep learning" --num-samples 5 --clean --evaluate --filter --threshold 0.6 --version --version-name ml_v1 --save out.json
```

`LLMGenerator` 默认 `model_name="gpt-4o"`，需要装 `openai` 并设置 `OPENAI_API_KEY`。缺 key 或调用报错时，`_call_openai()` 返回 `Error: ...` 文本，没装 `openai` 时返回 `Generated content for: ...`，两者都过不了后面的 `json.loads`，`generate_conversations()` 会改用 `Question about {topic} {i+1}` 这类占位样本，命令本身不会中断。

用配置字典跑一轮：

```python
from dataflywheel.pipeline import create_flywheel

flywheel = create_flywheel()
results = flywheel.run({
    "generate": {"type": "instructions", "topics": ["退款流程"], "num_samples": 2},
    "clean": {},
    "evaluate": {"required_fields": ["instruction", "output"]},
    "save": "instructions.json",
}, num_iterations=1)
```

## 自检

不装 torch、transformers、openai 也能跑下面两条命令，全程不联网。

```
python -m pytest -q
```

```
...................                                                      [100%]
19 passed in 0.32s
```

```
python selfcheck.py
```

```
[1/4] 包导入 PASS: create_flywheel 与 create_pipeline 可导入
[2/4] 清洗 PASS: 空白、HTML、标点、空记录
[3/4] 质量评分 PASS: overall=0.7535
[4/4] 版本管理 PASS: v1_20261209_183410
总计 4 项，4 项 PASS，0 项 FAIL
```

`tests/` 覆盖 `DataCleaner`、`DataQualityEvaluator`、`VersionManager` 和 `DataPipeline`；流水线测试用 monkeypatch 把生成步骤替换成固定样本，版本目录写在 pytest 的临时目录里。

## 能做什么

- `SyntheticDataGenerator.generate_conversations()` 要求模型返回 JSON 数组，截取前 `num_samples` 条，解析失败时生成 user、assistant 两个字段的占位对。
- `generate_instructions()` 造 `instruction` 与 `output`，`generate_trajectories()` 造 `thought`、`action`、`observation` 三段式步骤，`generate_preference_pairs()` 造 `chosen` 与 `rejected` 对。
- `DataCleaner.clean()` 对每个字符串字段依次套 `_remove_extra_whitespace`、`_fix_unicode_errors`、`_remove_html_tags`、`_normalize_punctuation` 四条规则，dict 和 list 会递归处理。
- `DataCleaner.remove_duplicates()` 用 `json.dumps(sort_keys=True)` 的结果做整条记录去重，`filter_empty()` 丢掉所有字段都为空的项。
- `truncate_long_texts()` 按 `max_length` 截断字符串字段，`validate_format()` 按 `required_fields` 剔除缺字段的记录。
- `DataQualityEvaluator.evaluate()` 输出 `per_item`、`average`、`quality_distribution` 三块，`average` 里含 `overall`，`quality_distribution` 按 0.5 和 0.8 分成 low、medium、high。
- `filter_by_quality()` 拿 `threshold` 与每条 `overall` 比大小，`set_weights()` 可以改 `length`、`language_quality`、`completeness`、`diversity` 四项的权重。
- `VersionManager.create_version()` 在 `data/v{序号}_{时间戳}/` 下写 `data.json`，并往 `versions.json` 追加一条带 `num_samples` 的记录。
- `create_version_from_parent()` 额外写上 `parent_version`，`tag_version()` 给版本加标签，`get_versions_by_tag()` 按标签查。
- `DataPipeline.run()` 认 `generate`、`clean`、`evaluate`、`filter`、`version`、`save` 六个配置键，按固定顺序执行并返回各步计数、`evaluation` 和 `version_id`。

## 实现

- `dataflywheel/synthetic_generator.py`：`LLMGenerator` 负责调 OpenAI 或本地 transformers 出文本，`SyntheticDataGenerator` 把文本拼成四种数据结构并负责落盘。
- `dataflywheel/data_cleaner.py`：`DataCleaner` 递归清理 dict 和 list，四条正则规则之外还提供去重、截断和空值过滤。
- `dataflywheel/quality_evaluator.py`：四个 `QualityMetric` 子类加 `DataQualityEvaluator`，负责逐条打分、算平均和分档。
- `dataflywheel/version_manager.py`：`VersionManager` 维护 `versions.json` 与每个版本的目录，支持父子关系、标签、列表、删除和对比。
- `dataflywheel/pipeline.py`：`DataPipeline` 把生成、清洗、评估、过滤、建版本、保存串起来，`FlywheelPipeline` 在外面套循环。
- `dataflywheel/cli.py`：把命令行开关翻译成 `config` 字典，分单次执行和 `--flywheel` 两种模式。
- `dataflywheel/__init__.py`：导出 `SyntheticDataGenerator`、`DataQualityEvaluator`、`VersionManager`、`DataPipeline`、`DataCleaner`、`create_pipeline`、`create_flywheel`。
- `examples/flywheel_example.py`：用三个机器学习话题跑两轮完整配置并打印每轮计数。

## 已知限制

- `_call_openai()` 的 `temperature` 固定为 0.7，没有重试也没有超时设置，异常被压成字符串后继续往下传。
- 解析失败时生成的占位样本形状和真样本一样（`Answer about {topic} 1`），下游单看文件分辨不出来。
- `DataPipeline.add_step()` 把函数存进 `pipeline_steps`，但 `run()` 从头到尾没读这个列表，自定义步骤不会被执行。
- `FlywheelPipeline.run()` 每轮复用同一份 `config`，不读上一轮产出的数据，也没有任何模型更新动作，循环之间互不影响。
- CLI 不暴露 `required_fields` 和 `truncate_length`；`--num-samples` 对 `trajectories` 和 `preference_pairs` 不起作用，这两类用的是 `_generate_data()` 里 `num_steps` 和 `num_pairs` 的默认值。
- `VersionManager.compare_versions()` 只比较条数，不做内容级 diff；`version_manager.py` 顶部的 `import subprocess` 也没有用上。
- `setup.py` 列了 `dvc`、`pyyaml`、`fastapi`、`uvicorn`、`pandas`、`scikit-learn`，仓库里没有对应的 import。
- `diversity` 指标用 `hash(text[:200])` 判重，结果只在单次进程内有效，两次运行之间不可比。
- 本地模型分支把带 prompt 的完整输出送进 `json.loads`，基本必然失败，最后还是落到占位样本。
