from .scoring import detect_cycles, calculate_task_score
from typing import List, Dict, Any


# ---------------------------------------------------------
# STRATEGY WEIGHTS (NEW)
# ---------------------------------------------------------
def get_strategy_weights(strategy: str):
    strategy = (strategy or "smart_balance").lower()

    # All weights must include 'dependencies'
    if strategy in ("smart", "smart_balance"):
        return {"urgency": 0.4, "importance": 0.4, "effort": 0.1, "dependencies": 0.1}

    if strategy == "fastest":
        return {"urgency": 0.2, "importance": 0.3, "effort": 0.4, "dependencies": 0.1}

    if strategy == "deadline":
        return {"urgency": 0.6, "importance": 0.2, "effort": 0.1, "dependencies": 0.1}

    # Default fallback
    return {"urgency": 0.4, "importance": 0.4, "effort": 0.1, "dependencies": 0.1}


# ---------------------------------------------------------
# MAIN NORMALIZATION + SCORING
# ---------------------------------------------------------
def normalize_and_analyze(tasks: List[Dict[str, Any]], weights):

    # Assign IDs for tasks missing ID
    for i, t in enumerate(tasks):
        if 'id' not in t:
            t['id'] = i + 1

    # Count reverse dependencies
    id_set = {t['id'] for t in tasks}
    dep_count = {tid: 0 for tid in id_set}

    for t in tasks:
        for d in t.get('dependencies', []) or []:
            if d in dep_count:
                dep_count[d] += 1

    for t in tasks:
        t['_dependent_count'] = dep_count.get(t['id'], 0)

    # Detect cycles
    cycles = detect_cycles(tasks)

    results = []

    for t in tasks:
        score, explanation = calculate_task_score(t, weights=weights)

        item = {
            "id": t['id'],
            "title": t.get('title'),
            "score": score,
            "explanation": explanation,
            "raw": t,
        }

        if t['id'] in cycles:
            item['cycle'] = True
            item['explanation']['cycle'] = "Circular dependency detected"

        results.append(item)

    # Default ordering by score
    results.sort(key=lambda x: x['score'], reverse=True)
    return results
