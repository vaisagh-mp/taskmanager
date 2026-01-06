from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from core.models import AuditLog

@receiver(post_save)
def audit_save(sender, instance, created, **kwargs):
    if sender.__name__ in ['Project', 'Task']:
        AuditLog.objects.create(
            organization=instance.organization,
            user=instance.created_by,
            action='create' if created else 'update',
            model_name=sender.__name__,
            object_id=instance.id,
            changes={},
            ip_address='127.0.0.1'
        )
