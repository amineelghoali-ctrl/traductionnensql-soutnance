from django import forms


class HumanQueryForm(forms.Form):
    human_query = forms.CharField(
        label="Phrase en langage humain",
        help_text="Exemple : affiche le nom et l'age des utilisateurs dont l'age est superieur a 30",
        widget=forms.Textarea(
            attrs={
                "rows": 5,
                "placeholder": "Ex: liste les produits dont le prix est inferieur a 100",
                "class": "query-input",
            }
        ),
        required=True,
    )
