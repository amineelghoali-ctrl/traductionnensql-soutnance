from django.db import connection


def get_database_schema():

    schema = ""

    with connection.cursor() as cursor:

        cursor.execute("SHOW TABLES")

        tables = cursor.fetchall()

        for table in tables:

            table_name = table[0]

            schema += f"\nTable {table_name}:\n"

            cursor.execute(f"DESCRIBE {table_name}")

            columns = cursor.fetchall()

            for column in columns:

                schema += f"- {column[0]}\n"

    return schema


def execute_sql_query(query):

    with connection.cursor() as cursor:

        cursor.execute(query)

        columns = [col[0] for col in cursor.description]

        rows = cursor.fetchall()

    results = []

    for row in rows:

        results.append(dict(zip(columns, row)))

    return results