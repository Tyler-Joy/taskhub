from django.conf import settings
from django.db import models


class Task(models.Model):
    STATUS_CHOICES = [
        ("TODO", "To do"),
        ("IN_PROGRESS", "In progress"),
        ("DONE", "Done"),
    ]

    # One user can own many tasks. Each task belongs to exactly one user.
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="tasks",
    )
    title = models.CharField(max_length=120)
    description = models.TextField(blank=True)
    due_date = models.DateField(blank=True, null=True)
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="TODO",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        permissions = [
            ("view_all_tasks", "Can view tasks belonging to any user"),
            ("change_any_task", "Can edit tasks belonging to any user"),
            ("delete_any_task", "Can delete tasks belonging to any user"),
        ]

    def __str__(self):
        return self.title
