import requests
import re

from .database_service import get_database_schema


def clean_sql_response(response_text):

    response_text = response_text.replace("```sql", "")
    response_text = response_text.replace("```", "")

    sql_match = re.search(
        r"(SELECT|INSERT|UPDATE|DELETE).*",
        response_text,
        re.IGNORECASE | re.DOTALL
    )

    if sql_match:
        return sql_match.group(0).strip()

    return response_text.strip()


def generate_sql(question):

    schema = get_database_schema()

    prompt = f"""
    Tu es un expert SQL.

    Voici le schéma de la base :

    {schema}

    Génère uniquement une requête SQL valide.
    Sans explication.
    Sans markdown.
    Sans texte supplémentaire.

    Question :
    {question}
    """

    response = requests.post(

        "http://localhost:11434/api/generate",

        json={
            "model": "llama3",
            "prompt": prompt,
            "stream": False
        }

    )

    result = response.json()

    cleaned_sql = clean_sql_response(result["response"])

    return cleaned_sql