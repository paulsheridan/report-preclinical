from .models import AuditEvent


def record_event(
    *,
    organization,
    action: str,
    entity_type: str,
    entity_id: str,
    actor_user=None,
    metadata: dict | None = None,
) -> None:
    AuditEvent.objects.create(
        organization=organization,
        actor_user=actor_user,
        action=action,
        entity_type=entity_type,
        entity_id=entity_id,
        metadata_json=metadata or {},
    )
