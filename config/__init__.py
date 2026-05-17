import pymysql
pymysql.install_as_MySQLdb()

# 1. Ignorer la vérification stricte de la version du serveur de base de données
from django.db.backends.base.base import BaseDatabaseWrapper
BaseDatabaseWrapper.check_database_version_supported = lambda self: None

# 2. Contourner les propriétés en lecture seule de DatabaseFeatures
from django.db.backends.mysql.features import DatabaseFeatures

# Redéfinition dynamique sous forme de fonctions/propriétés pour court-circuiter Django
DatabaseFeatures.can_return_columns_from_insert = property(lambda self: False)
DatabaseFeatures.can_return_rows_from_bulk_insert = property(lambda self: False)
DatabaseFeatures.has_select_for_update_returning = property(lambda self: False)