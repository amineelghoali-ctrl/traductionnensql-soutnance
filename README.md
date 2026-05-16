# Outil de transformation langage naturel vers SQL

Projet Django qui transforme une phrase simple en francais en requete SQL.

## Fonctionnalites

- Interface web avec formulaire de saisie.
- Transformation de phrases comme `liste les produits dont le prix est inferieur a 100`.
- Tri et limite : `liste les produits trie par prix decroissant limite a 5`.
- Comptage : `compte les commandes`.
- API JSON : `POST /api/transform/`.
- Support des tables `utilisateurs`, `produits` et `commandes`.
- Historique des dernieres generations via le modele `QueryLog`.
- Tests unitaires pour la logique de transformation.

## Lancer le projet

```powershell
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Ouvrez ensuite `http://127.0.0.1:8000/`.

## Utiliser l'API

```powershell
Invoke-RestMethod `
  -Uri http://127.0.0.1:8000/api/transform/ `
  -Method Post `
  -ContentType "application/json" `
  -Body '{"question": "montre tous les produits"}'
```

## Fichiers principaux

- `assistant_sql/transformer.py` : logique langage naturel vers SQL.
- `assistant_sql/forms.py` : formulaire Django.
- `assistant_sql/views.py` : vue principale et sauvegarde de l'historique.
- `assistant_sql/templates/assistant_sql/home.html` : interface HTML.
- `assistant_sql/static/assistant_sql/styles.css` : style de l'interface.
- `assistant_sql/models.py` : modele `QueryLog`.
- `assistant_sql/tests.py` : tests unitaires.
