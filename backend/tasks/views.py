from rest_framework.decorators import api_view
from rest_framework.response import Response
from .utils import normalize_and_analyze, get_strategy_weights
import json
import datetime


# ---------------------------------------------------------
# POST /api/tasks/analyze/
# ---------------------------------------------------------
@api_view(['POST'])
def analyze_tasks(request):

    # Extract tasks from POST JSON
    data = request.data
    tasks = data if isinstance(data, list) else data.get('tasks', [])

    if not tasks:
        return Response(
            {"error": "No tasks provided. Send a JSON array or {'tasks':[...]}"},
            status=400
        )

    # Read strategy from query params (default = smart_balance)
    strategy = request.query_params.get('strategy', 'smart_balance')

    # Get correct scoring weights for this strategy
    weights = get_strategy_weights(strategy)

    # Compute results
    results = normalize_and_analyze(tasks, weights=weights)

    # Apply extra sorting depending on strategy
    if strategy == 'fastest':
        # Sort by lowest effort
        results.sort(key=lambda x: x['raw'].get('estimated_hours', 999))

    elif strategy == 'deadline':
        # Sort by earliest due date
        def due_key(item):
            d = item['raw'].get('due_date')
            try:
                return datetime.datetime.strptime(d, "%Y-%m-%d")
            except:
                return datetime.datetime.max
        results.sort(key=due_key)

    else:
        # Smart balance (default)
        results.sort(key=lambda x: x['score'], reverse=True)

    return Response(results)


# ---------------------------------------------------------
# GET /api/tasks/suggest/?tasks=[...]
# ---------------------------------------------------------
@api_view(['GET'])
def suggest_tasks(request):

    tasks_json = request.GET.get('tasks')

    if not tasks_json:
        return Response({"error": "Provide tasks JSON in 'tasks' query param"}, status=400)

    try:
        tasks = json.loads(tasks_json)
    except Exception:
        return Response({"error": "Invalid JSON in tasks param"}, status=400)

    # ALWAYS use smart balance for suggestion
    weights = get_strategy_weights("smart_balance")

    results = normalize_and_analyze(tasks, weights=weights)

    # Return top 3 suggestions
    top3 = results[:3]

    # Add explanation text
    for r in top3:
        r['why'] = f"Score {r['score']}: " + "; ".join([f"{k}: {v}" for k, v in r['explanation'].items()])

    return Response(top3)
