from dataflywheel.data_cleaner import DataCleaner


def test_remove_extra_whitespace():
    cleaner = DataCleaner()
    data = [{"text": "  hello   world \n\t"}]
    assert cleaner.clean(data) == [{"text": "hello world"}]


def test_remove_html_tags():
    cleaner = DataCleaner()
    data = [{"text": "<p>Hello <b>world</b></p>"}]
    assert cleaner.clean(data) == [{"text": "Hello world"}]


def test_fix_unicode_errors():
    cleaner = DataCleaner()
    data = [{"text": "ok\ud800bad"}]
    assert cleaner.clean(data) == [{"text": "ok?bad"}]


def test_normalize_punctuation():
    cleaner = DataCleaner()
    data = [{"text": "你好，世界。好的！是吗？注意：测试；"}]
    assert cleaner.clean(data) == [{"text": "你好,世界.好的!是吗?注意:测试;"}]


def test_clean_nested_structures():
    cleaner = DataCleaner()
    data = [{"outer": {"inner": "  a   b  "}, "items": [{"text": "c   d"}]}]
    assert cleaner.clean(data) == [
        {"outer": {"inner": "a b"}, "items": [{"text": "c d"}]}
    ]


def test_remove_duplicates():
    cleaner = DataCleaner()
    data = [
        {"a": 1, "b": {"c": 2}},
        {"b": {"c": 2}, "a": 1},
        {"a": 2},
    ]
    assert cleaner.remove_duplicates(data) == [
        {"a": 1, "b": {"c": 2}},
        {"a": 2},
    ]


def test_filter_empty():
    cleaner = DataCleaner()
    data = [
        {"text": ""},
        {"text": "   "},
        {"text": "kept"},
        {"text": [], "other": {}},
    ]
    assert cleaner.filter_empty(data) == [{"text": "kept"}]


def test_truncate_long_texts():
    cleaner = DataCleaner()
    data = [{"a": "123456", "b": {"c": "abcdef"}}]
    assert cleaner.truncate_long_texts(data, max_length=3) == [
        {"a": "123", "b": {"c": "abc"}}
    ]


def test_validate_format():
    cleaner = DataCleaner()
    data = [
        {"x": 1, "y": 2},
        {"x": 1},
        {"x": 1, "y": None},
    ]
    assert cleaner.validate_format(data, ["x", "y"]) == [
        {"x": 1, "y": 2},
        {"x": 1, "y": None},
    ]
