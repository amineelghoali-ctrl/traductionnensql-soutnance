from django.db import models


class QueryLog(models.Model):
    human_query = models.TextField()
    generated_sql = models.TextField(blank=True)
    success = models.BooleanField(default=True)
    error = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        preview = self.human_query[:50]
        return f"QueryLog({preview}{'...' if len(self.human_query) > 50 else ''})"
    

class QueryHistory(models.Model):

    question = models.TextField()

    sql_query = models.TextField()

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):

        return self.question
