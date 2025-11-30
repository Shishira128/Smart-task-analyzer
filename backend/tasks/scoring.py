
from datetime import date, datetime
from typing import Dict, List, Any

DEFAULT_WEIGHTS = {
    "urgency": 0.4,
    "importance": 0.35,
    "effort": 0.15,
    "dependencies": 0.10
}

def parse_date(value):
    if not value:
        return None
    if isinstance(value, date):
        return value
    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except Exception:
        return None

def detect_cycles(tasks: List[Dict]) -> List[Any]:
    id_to_deps = {}
    for t in tasks:
        tid = t.get('id')
        deps = t.get('dependencies') or []
        id_to_deps[tid] = [d for d in deps if d is not None]

    visited = {}
    in_cycle = set()

    def dfs(node, stack):
        state = visited.get(node, 0)
        if state == 1:
            in_cycle.update(stack)
            return
        if state == 2:
            return
        visited[node] = 1
        stack.add(node)
        for neigh in id_to_deps.get(node, []):
            if neigh in id_to_deps:
                dfs(neigh, stack)
        visited[node] = 2
        stack.remove(node)

    for n in list(id_to_deps.keys()):
        if visited.get(n, 0) == 0:
            dfs(n, set())
    return list(in_cycle)

def calculate_task_score(task: Dict[str, Any], weights=DEFAULT_WEIGHTS) -> (float, Dict):
    today = date.today()
    due_date = parse_date(task.get("due_date"))
    importance = int(task.get("importance") or 5)
    estimated_hours = float(task.get("estimated_hours") or 1.0)
    dependent_count = int(task.get("_dependent_count", 0))

    score = 0.0
    explanation = {}

    # urgency
    if due_date is None:
        urgency_score = 0.0
        explanation['urgency'] = "no due date"
    else:
        days_until = (due_date - today).days
        if days_until < 0:
            urgency_score = 1.0
            explanation['urgency'] = f"OVERDUE by {-days_until} days"
        else:
            if days_until <= 3:
                urgency_score = 0.95
            elif days_until <= 7:
                urgency_score = 0.7
            elif days_until <= 30:
                urgency_score = 0.4
            else:
                urgency_score = 0.1
            explanation['urgency'] = f"{days_until} days until due"

    score += urgency_score * weights["urgency"] * 100

    # importance
    imp_norm = max(1, min(10, importance)) / 10.0
    explanation['importance'] = f"{importance}/10"
    score += imp_norm * weights["importance"] * 100

    # effort
    if estimated_hours <= 0:
        effort_score = 0.6
    elif estimated_hours <= 1:
        effort_score = 0.9
    elif estimated_hours <= 3:
        effort_score = 0.6
    else:
        effort_score = 0.2
    explanation['effort'] = f"{estimated_hours}h estimated"
    score += effort_score * weights["effort"] * 100

    # dependencies
    dep_score = min(1.0, dependent_count / 3.0)
    explanation['dependencies'] = f"{dependent_count} dependent tasks"
    dep_weight = weights.get("dependencies", 0.1)
    score += dep_score * dep_weight * 100


    return round(score, 2), explanation
