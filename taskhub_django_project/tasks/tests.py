from django.contrib.auth.models import Group, Permission, User
from django.test import TestCase
from django.urls import reverse

from .forms import TaskForm
from .models import Task


class TaskHubTests(TestCase):
    def setUp(self):
        self.alice = User.objects.create_user(username="alice", password="TestPass!234")
        self.bob = User.objects.create_user(username="bob", password="TestPass!234")
        self.alice_task = Task.objects.create(owner=self.alice, title="Alice task")
        self.bob_task = Task.objects.create(owner=self.bob, title="Bob task")

    def test_dashboard_requires_login(self):
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("login"), response.url)

    def test_user_sees_only_their_own_tasks(self):
        self.client.force_login(self.alice)
        response = self.client.get(reverse("dashboard"))
        self.assertContains(response, "Alice task")
        self.assertNotContains(response, "Bob task")

    def test_user_cannot_read_another_users_task(self):
        self.client.force_login(self.alice)
        response = self.client.get(reverse("task_detail", args=[self.bob_task.pk]))
        self.assertEqual(response.status_code, 403)

    def test_user_cannot_update_or_delete_another_users_task(self):
        self.client.force_login(self.alice)
        update_response = self.client.get(reverse("task_update", args=[self.bob_task.pk]))
        delete_response = self.client.get(reverse("task_delete", args=[self.bob_task.pk]))
        self.assertEqual(update_response.status_code, 403)
        self.assertEqual(delete_response.status_code, 403)

    def test_user_can_create_task_owned_by_themselves(self):
        self.client.force_login(self.alice)
        response = self.client.post(
            reverse("task_create"),
            {"title": "My new task", "description": "Details", "due_date": "", "status": "TODO"},
        )
        self.assertEqual(response.status_code, 302)
        new_task = Task.objects.get(title="My new task")
        self.assertEqual(new_task.owner, self.alice)

    def test_task_form_rejects_short_title(self):
        form = TaskForm(data={"title": "ab", "description": "", "due_date": "", "status": "TODO"})
        self.assertFalse(form.is_valid())
        self.assertIn("title", form.errors)

    def test_moderator_can_view_and_manage_other_users_tasks(self):
        moderators, _ = Group.objects.get_or_create(name="Moderators")
        moderator_permissions = Permission.objects.filter(
            content_type__app_label="tasks",
            codename__in=["view_all_tasks", "change_any_task", "delete_any_task"],
        )
        moderators.permissions.set(moderator_permissions)
        self.alice.groups.add(moderators)
        # Fetch a fresh user so Django's permission cache is not stale.
        moderator = User.objects.get(pk=self.alice.pk)
        self.client.force_login(moderator)

        detail_response = self.client.get(reverse("task_detail", args=[self.bob_task.pk]))
        edit_response = self.client.get(reverse("task_update", args=[self.bob_task.pk]))
        delete_response = self.client.get(reverse("task_delete", args=[self.bob_task.pk]))

        self.assertEqual(detail_response.status_code, 200)
        self.assertEqual(edit_response.status_code, 200)
        self.assertEqual(delete_response.status_code, 200)

    def test_registration_creates_and_logs_in_user(self):
        response = self.client.post(
            reverse("register"),
            {
                "first_name": "Casey",
                "last_name": "Student",
                "username": "casey",
                "email": "casey@example.com",
                "password1": "A-strong-password-789",
                "password2": "A-strong-password-789",
            },
        )
        self.assertEqual(response.status_code, 302)
        user = User.objects.get(username="casey")
        self.assertEqual(user.email, "casey@example.com")
        self.assertEqual(int(self.client.session["_auth_user_id"]), user.pk)
