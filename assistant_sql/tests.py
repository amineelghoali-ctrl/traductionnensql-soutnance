import json

from django.test import TestCase
from django.urls import reverse

from .models import QueryLog
from .llm_service import TransformError, transform_to_sql


class TransformerTests(TestCase):
    def test_transform_basic_select(self):
        sql = transform_to_sql(
            "affiche le nom et l'age des utilisateurs dont l'age est superieur a 30"
        )
        self.assertEqual(sql, "SELECT nom, age FROM utilisateurs WHERE age > 30;")

    def test_transform_all_products(self):
        sql = transform_to_sql("montre tous les produits")
        self.assertEqual(sql, "SELECT * FROM produits;")

    def test_transform_like_condition(self):
        sql = transform_to_sql("liste les produits dont le nom contient robot")
        self.assertEqual(sql, "SELECT * FROM produits WHERE nom LIKE '%robot%';")

    def test_transform_count_query(self):
        sql = transform_to_sql("compte les commandes")
        self.assertEqual(sql, "SELECT COUNT(*) FROM commandes;")

    def test_transform_order_and_limit(self):
        sql = transform_to_sql("liste les produits trie par prix decroissant limite a 5")
        self.assertEqual(sql, "SELECT * FROM produits ORDER BY prix DESC LIMIT 5;")

    def test_transform_rejects_unknown_column(self):
        with self.assertRaises(TransformError):
            transform_to_sql("affiche la couleur des produits")

    def test_transform_rejects_unknown_table(self):
        with self.assertRaises(TransformError):
            transform_to_sql("affiche le nom des factures")

    def test_transform_rejects_unparsed_condition(self):
        with self.assertRaises(TransformError):
            transform_to_sql("liste les produits dont le prix autour de 100")


class TransformApiTests(TestCase):
    def test_api_returns_sql_and_logs_query(self):
        response = self.client.post(
            reverse("assistant_sql:transform_api"),
            data=json.dumps({"question": "montre tous les produits"}),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["sql"], "SELECT * FROM produits;")
        self.assertEqual(QueryLog.objects.count(), 1)

    def test_api_rejects_empty_question(self):
        response = self.client.post(
            reverse("assistant_sql:transform_api"),
            data=json.dumps({"question": ""}),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 400)

    def test_api_logs_transform_errors(self):
        response = self.client.post(
            reverse("assistant_sql:transform_api"),
            data=json.dumps({"question": "affiche la couleur des produits"}),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("Colonne inconnue", response.json()["error"])
        self.assertEqual(QueryLog.objects.count(), 1)
        self.assertFalse(QueryLog.objects.first().success)
