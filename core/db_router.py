class TenantDatabaseRouter:

    def db_for_read(self, model, **hints):
        request = hints.get('request')
        return getattr(request, 'tenant_db', None)

    def db_for_write(self, model, **hints):
        request = hints.get('request')
        return getattr(request, 'tenant_db', None)

    def allow_relation(self, obj1, obj2, **hints):
        return obj1._state.db == obj2._state.db

    def allow_migrate(self, db, app_label, model_name=None, **hints):
        return True
