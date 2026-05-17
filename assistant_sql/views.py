import json

from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from .llm_service import transform_to_sql
from .models import QueryLog
from .services.database_service import execute_sql_query
from .services.llm_service import generate_sql


@csrf_exempt
@require_POST
def execute_sql(request):

    try:
        payload = json.loads(request.body.decode("utf-8"))
    except json.JSONDecodeError:
        return JsonResponse({"error": "JSON invalide."}, status=400)

    sql = str(payload.get("sql", "")).strip()

    if not sql:
        return JsonResponse({"error": "Champ 'sql' requis."}, status=400)

    try:
        results = execute_sql_query(sql)

        if results:
            columns = list(results[0].keys())
            rows = [list(r.values()) for r in results]
        else:
            columns = []
            rows = []

        return JsonResponse({"columns": columns, "rows": rows})

    except Exception as exc:
        return JsonResponse({"error": str(exc)}, status=400)


def home(request):

    sql_query = ""
    question = ""
    results = []
    error_message = ""

    if request.method == "POST":

        question = request.POST.get("question", "").strip()

        if question:

            try:

                sql_query = generate_sql(question)

                results = execute_sql_query(sql_query)

                QueryLog.objects.create(

                    human_query=question,

                    generated_sql=sql_query,

                    success=True,

                    error="",
                )

            except Exception as exc:

                error_message = str(exc)

                QueryLog.objects.create(

                    human_query=question,

                    generated_sql=sql_query,

                    success=False,

                    error=error_message,
                )

    return render(

        request,

        "home.html",

        {

            "question": question,

            "sql_query": sql_query,

            "results": results,

            "error_message": error_message,
        },
    )


@csrf_exempt
@require_POST
def transform_api(request):

    try:

        payload = json.loads(request.body.decode("utf-8"))

    except json.JSONDecodeError:

        return JsonResponse(

            {"error": "JSON invalide."},

            status=400
        )

    question = str(payload.get("question", "")).strip()

    if not question:

        return JsonResponse(

            {"error": "Le champ question est obligatoire."},

            status=400
        )

    try:

        sql_result = transform_to_sql(question)

        QueryLog.objects.create(

            human_query=question,

            generated_sql=sql_result,

            success=bool(sql_result),

            error="" if sql_result else "Phrase impossible a analyser.",
        )

    except Exception as exc:

        QueryLog.objects.create(

            human_query=question,

            generated_sql="",

            success=False,

            error=str(exc),
        )

        return JsonResponse(

            {"error": str(exc)},

            status=400
        )

    return JsonResponse(

        {

            "question": question,

            "sql": sql_result
        }
    )


def historique(request):

    histories = QueryLog.objects.all().order_by('-id')

    return render(

        request,

        'historique.html',

        {

            'histories': histories
        }
    )