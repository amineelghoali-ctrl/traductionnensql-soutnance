import re
import unicodedata


SCHEMA = {
    "utilisateurs": ["id", "nom", "prenom", "age", "email"],
    "produits": ["id", "nom", "prix", "categorie", "stock"],
    "commandes": ["id", "utilisateur_id", "produit_id", "quantite", "date"],
}


class TransformError(ValueError):
    pass


TABLE_ALIASES = {
    "client": "utilisateurs",
    "clients": "utilisateurs",
    "user": "utilisateurs",
    "users": "utilisateurs",
    "utilisateur": "utilisateurs",
    "utilisateurs": "utilisateurs",
    "article": "produits",
    "articles": "produits",
    "produit": "produits",
    "produits": "produits",
    "commande": "commandes",
    "commandes": "commandes",
}

COLUMN_ALIASES = {
    "categorie": "categorie",
    "categories": "categorie",
    "courriel": "email",
    "e-mail": "email",
    "mail": "email",
    "prenom": "prenom",
    "quantite": "quantite",
}

COMPARATORS = (
    ("superieur ou egal a", ">="),
    ("inferieur ou egal a", "<="),
    ("plus grand ou egal a", ">="),
    ("plus petit ou egal a", "<="),
    ("superieur a", ">"),
    ("plus grand que", ">"),
    ("inferieur a", "<"),
    ("plus petit que", "<"),
    ("different de", "!="),
    ("egal a", "="),
    ("egale a", "="),
    ("est egal a", "="),
    ("est egale a", "="),
    ("contient", "LIKE"),
    ("comme", "LIKE"),
    ("commence par", "LIKE_START"),
    ("se termine par", "LIKE_END"),
)


def strip_accents(text: str) -> str:
    return "".join(
        char
        for char in unicodedata.normalize("NFD", text)
        if unicodedata.category(char) != "Mn"
    )


def clean_text(text: str) -> str:
    normalized = strip_accents(text.lower())
    normalized = normalized.replace("'", " ")
    normalized = re.sub(r"[?!;]+", "", normalized)
    return " ".join(normalized.split())


def canonical_column(column: str) -> str:
    column = column.strip()
    column = re.sub(r"^(le|la|les|des|du|de|l)\s+", "", column)
    column = COLUMN_ALIASES.get(column, column)
    return strip_accents(column).replace(" ", "_")


def validate_table(table: str) -> str:
    if table not in SCHEMA:
        raise TransformError(f"Table inconnue : {table}.")
    return table


def validate_column(column: str, table: str) -> str:
    if column not in SCHEMA[table]:
        raise TransformError(f"Colonne inconnue pour {table} : {column}.")
    return column


def parse_columns(text: str, table: str | None = None) -> str:
    text = text.strip()
    text = re.sub(r"^(le|la|les|des|du|de|l)\s+", "", text)
    if re.fullmatch(r"(le|la|les|des|tout|tous|toutes|all)(\s+les?)?", text):
        return "*"

    raw_columns = re.split(r"\s*,\s*|\s+et\s+", text)
    columns = [canonical_column(column) for column in raw_columns if column.strip()]
    if table:
        columns = [validate_column(column, table) for column in columns]
    return ", ".join(columns) if columns else "*"


def parse_table(text: str) -> str:
    text = text.strip()
    text = re.sub(r"^(le|la|les|des|du|de|l)\s+", "", text)
    return TABLE_ALIASES.get(text, text)


def format_value(value: str, operator: str) -> str:
    value = value.strip().strip(".")
    value = re.sub(r"^(le|la|les|des|du|de|l)\s+", "", value)

    if operator == "LIKE":
        return f"'%{value}%'"
    if operator == "LIKE_START":
        return f"'{value}%'"
    if operator == "LIKE_END":
        return f"'%{value}'"
    if re.fullmatch(r"-?\d+([.,]\d+)?", value):
        return value.replace(",", ".")
    return f"'{value}'"


def parse_condition(text: str, table: str) -> str:
    text = text.strip().strip(".")
    text = re.sub(r"^(les?|la|des|du|de|l)\s+", "", text)
    text = re.sub(r"\best\s+", "", text, count=1)

    for phrase, operator in COMPARATORS:
        if phrase in text:
            left, right = [part.strip() for part in text.split(phrase, 1)]
            if not left or not right:
                raise TransformError("Condition incomplete.")
            column = validate_column(canonical_column(left), table)
            sql_operator = "LIKE" if operator.startswith("LIKE") else operator
            return f"{column} {sql_operator} {format_value(right, operator)}"

    raise TransformError("Condition impossible a analyser.")


def detect_table(question: str) -> str:
    for alias, canonical in TABLE_ALIASES.items():
        if re.search(rf"\b{re.escape(alias)}\b", question):
            return canonical
    return "utilisateurs"


def split_condition(question: str) -> tuple[str, str]:
    match = re.search(r"\b(dont|ou|where)\b\s+(?P<condition>.+)$", question)
    if not match:
        return question, ""
    return question[: match.start()].strip(), match.group("condition").strip()


def extract_limit(question: str) -> tuple[str, str]:
    match = re.search(r"\b(?:limite a|maximum|top)\s+(?P<limit>\d+)\b", question)
    if not match:
        return question, ""
    cleaned = (question[: match.start()] + question[match.end() :]).strip()
    return " ".join(cleaned.split()), match.group("limit")


def extract_order(question: str) -> tuple[str, str]:
    match = re.search(
        r"\b(?:trie|ordonne|classe)\s+par\s+(?P<column>[a-z_ ]+?)"
        r"(?:\s+(?P<direction>croissant|decroissant|asc|desc))?$",
        question,
    )
    if not match:
        return question, ""

    column = canonical_column(match.group("column"))
    direction = match.group("direction") or "asc"
    sql_direction = "DESC" if direction in {"decroissant", "desc"} else "ASC"
    cleaned = question[: match.start()].strip()
    return cleaned, f"ORDER BY {column} {sql_direction}"


def is_count_query(question: str) -> bool:
    return bool(re.match(r"^(compte|combien|nombre de)\b", question))


def transform_to_sql(question: str) -> str:
    question_norm = clean_text(question)
    if not question_norm:
        return ""

    question_norm = question_norm.replace("affiche moi", "affiche")
    question_norm = question_norm.replace("montre moi", "montre")
    question_norm, limit = extract_limit(question_norm)
    question_norm, order_by = extract_order(question_norm)
    question_without_condition, raw_condition = split_condition(question_norm)

    table = detect_table(question_without_condition)
    columns = "COUNT(*)" if is_count_query(question_without_condition) else "*"

    select_match = re.search(
        r"^(?:affiche|montre|liste|selectionne|select)\s+(?P<cols>.+?)"
        r"(?:\s+(?:de|des|dans|en)\s+(?P<table>[a-z_]+))?$",
        question_without_condition,
    )
    if select_match:
        raw_columns = select_match.group("cols").strip()
        raw_table = select_match.group("table")
        if raw_table:
            table = parse_table(raw_table)
        table = validate_table(table)
        for alias in TABLE_ALIASES:
            raw_columns = re.sub(rf"\b{re.escape(alias)}\b", "", raw_columns).strip()
        columns = parse_columns(raw_columns, table)
    else:
        table = validate_table(table)

    if order_by:
        order_column_match = re.search(r"ORDER BY\s+(?P<column>[a-z_]+)\s+", order_by)
        if order_column_match:
            validate_column(order_column_match.group("column"), table)

    condition = parse_condition(raw_condition, table) if raw_condition else ""
    sql = f"SELECT {columns} FROM {table}"
    if condition:
        sql += f" WHERE {condition}"
    if order_by:
        sql += f" {order_by}"
    if limit:
        sql += f" LIMIT {limit}"
    return f"{sql};"
