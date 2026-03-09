from django.core.exceptions import PermissionDenied

from .models import Membership, Organization


def get_active_organization_for_user(user) -> Organization:
    membership = (
        Membership.objects.select_related("organization")
        .filter(user=user, is_active=True)
        .order_by("created_at")
        .first()
    )
    if not membership:
        raise PermissionDenied("No active organization membership for current user.")
    return membership.organization
