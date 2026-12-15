import json
from models.custom_ai.evaluator import evaluate_on_test


if __name__ == "__main__":
    report = evaluate_on_test()
    print(json.dumps(report, ensure_ascii=False, indent=2))
