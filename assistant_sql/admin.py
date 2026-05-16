from django.contrib import admin
from .models import QueryLog


@admin.register(QueryLog)
class QueryLogAdmin(admin.ModelAdmin):
    list_display = ('created_at', 'human_query', 'success')
    list_filter = ('success', 'created_at')
    search_fields = ('human_query', 'generated_sql')
    ordering = ('-created_at',)
