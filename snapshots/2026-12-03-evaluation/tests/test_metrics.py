import pytest
from sentinelaid_eval.metrics import evaluate_rows

def test_overall_and_category_metrics():
    gold = [{"id":"1","category":"water","gold":"present"},
            {"id":"2","category":"water","gold":"absent"}]
    pred = [{"id":"1","category":"water","predicted":"present"},
            {"id":"2","category":"water","predicted":"present"}]
    result = evaluate_rows(gold, pred)
    assert result["overall"]["tp"] == 1
    assert result["overall"]["fp"] == 1
    assert result["overall"]["precision"] == 0.5
    assert result["by_category"]["water"]["n"] == 2

def test_mismatched_ids_rejected():
    with pytest.raises(ValueError):
        evaluate_rows([{"id":"a","category":"x","gold":"present"}], [])

def test_invalid_label_rejected():
    with pytest.raises(ValueError):
        evaluate_rows([{"id":"a","category":"x","gold":"maybe"}],
                      [{"id":"a","category":"x","predicted":"present"}])
