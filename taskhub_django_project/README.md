# TaskHub — Django CRUD and Permissions Project

TaskHub is a task manager designed to demonstrate Django authentication, user-owned data, ModelForms, database relationships, protected pages, and authorization with Django permissions and groups.

## Features

- Sign up, log in, and log out.
- Create, read, update, and delete tasks.
- Every task is connected to its owner through a `ForeignKey` to Django's user model.
- Regular users can manage only their own tasks.
- Users in the **Moderators** group can view, edit, and delete tasks belonging to any user.
- `TaskForm` and `RegistrationForm` validate submitted data.
- Login-required pages and server-side permission checks.
- Individual CSS files for each page.

## Run the project locally

You need Python 3.10 or newer.

1. Extract this project ZIP file.
2. Open a terminal in the folder containing `manage.py`.
3. Create and activate a virtual environment (recommended).

   **Windows**
   ```bash
   py -m venv venv
   venv\Scripts\activate
   ```

   **macOS/Linux**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

4. Install Django:
   ```bash
   pip install -r requirements.txt
   ```

5. Create the database tables:
   ```bash
   python manage.py migrate
   ```

6. Create the Moderator group and give it the project permissions:
   ```bash
   python manage.py setup_roles
   ```

7. Start the website:
   ```bash
   python manage.py runserver
   ```

8. Open http://127.0.0.1:8000/ in your browser and register an account.

## Give a user Moderator permissions

First create the Moderator group by running `python manage.py setup_roles`.

Then open the Django shell:

```bash
python manage.py shell
```

Run these Python commands, replacing `teacher_username` with the username you want to promote:

```python
from django.contrib.auth.models import User, Group
teacher = User.objects.get(username="teacher_username")
moderators = Group.objects.get(name="Moderators")
teacher.groups.add(moderators)
```

The promoted user can now see and manage all tasks. New accounts are not automatically given moderator access.

To create an administrator account for Django's admin site, use:

```bash
python manage.py createsuperuser
```

## Main pages

| URL | Purpose | Access |
|---|---|---|
| `/` | Task dashboard | Logged-in users |
| `/tasks/new/` | Create a task | Logged-in users |
| `/tasks/<id>/` | View a task | Owner or Moderator |
| `/tasks/<id>/edit/` | Edit a task | Owner or Moderator |
| `/tasks/<id>/delete/` | Delete a task | Owner or Moderator |
| `/register/` | Create an account | Signed-out users |
| `/login/` | Log in | Signed-out users |
| `/logout/` | Log out | Logged-in users (POST request) |

## How the assignment requirements are met

- **Sign-up, log in, logout:** implemented with Django authentication.
- **Create/read/update/delete:** task views implement all four CRUD actions.
- **Data associated with the user:** each `Task` has an `owner` ForeignKey.
- **Form objects:** `RegistrationForm` and `TaskForm` validate user input.
- **Database relationship:** `Task.owner` uses `settings.AUTH_USER_MODEL` with `on_delete=models.CASCADE`.
- **Protected pages:** task views use `login_required`.
- **Permissions and Groups:** `setup_roles` creates a Moderators group and assigns the custom `view_all_tasks`, `change_any_task`, and `delete_any_task` permissions. View logic checks these permissions before exposing or changing another user's task.

## Tests

Run the included tests with:

```bash
python manage.py test
```

## GitHub submission

Create a new GitHub repository and upload the extracted project files. Include `manage.py`, `taskhub/`, `tasks/`, `templates/`, and `static/`.

Do not commit your virtual environment or local `db.sqlite3` file. The `.gitignore` file already excludes both.

This project uses a development-only `SECRET_KEY` and `DEBUG = True`. Before deploying to a public server, use an environment variable for `SECRET_KEY`, set `DEBUG = False`, configure `ALLOWED_HOSTS`, and configure HTTPS/security settings.
