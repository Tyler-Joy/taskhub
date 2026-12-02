from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Create the Moderators group and grant it task moderation permissions."

    def handle(self, *args, **options):
        group, created = Group.objects.get_or_create(name="Moderators")
        permission_codenames = [
            "add_task",
            "view_task",
            "change_task",
            "delete_task",
            "view_all_tasks",
            "change_any_task",
            "delete_any_task",
        ]
        permissions = Permission.objects.filter(
            content_type__app_label="tasks",
            codename__in=permission_codenames,
        )
        group.permissions.set(permissions)

        if created:
            self.stdout.write(self.style.SUCCESS("Created the Moderators group."))
        else:
            self.stdout.write("Updated the existing Moderators group.")

        self.stdout.write(
            self.style.SUCCESS(f"Assigned {permissions.count()} task permissions to Moderators.")
        )
