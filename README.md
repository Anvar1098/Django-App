# ToDo App

A comprehensive task management application built with Django, featuring tasks, projects, notes, drawings, and more.

## Features

- **Task Management**: Create, update, and organize tasks with priorities, due dates, categories, and subtasks
- **Projects**: Organize tasks into projects with progress tracking
- **Notes System**: Rich text notes with notebooks, tags, and diagrams
- **Drawing Canvas**: Create and save drawings linked to tasks, notes, or projects
- **File Attachments**: Attach files to tasks, notes, and projects
- **Categories & Tags**: Organize tasks and notes with custom categories and tags
- **Comments & Activity Logs**: Track changes and collaborate with comments
- **Notifications**: In-app notifications for task deadlines and updates
- **User Profiles**: Customizable user profiles with images
- **Search**: Unified search across tasks, notes, and projects
- **Email Reminders**: Configure email reminders for tasks

## Tech Stack

- **Backend**: Django 6.0
- **Database**: SQLite (development) / MySQL (production)
- **Frontend**: Bootstrap 5, Crispy Forms
- **Rich Text Editor**: TinyMCE
- **Python**: 3.x
- **Additional Packages**:
  - django-crispy-forms (Bootstrap 5 forms)
  - django-filter (Advanced filtering)
  - django-tinymce (Rich text editing)
  - python-decouple (Environment variables)
  - PyMySQL (MySQL adapter)

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd ToDoApp
```

2. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Configure environment variables:
Create a `.env` file (for production) or use default SQLite (for development).

5. Run migrations:
```bash
python manage.py migrate
```

6. Create superuser (optional):
```bash
python manage.py createsuperuser
```

7. Run development server:
```bash
python manage.py runserver
```

## Quick Start

1. Register a new account or login
2. Create your first task
3. Organize tasks into projects
4. Use notebooks for notes
5. Attach files and create drawings

## Project Structure

```
ToDoApp/
├── config/          # Django project settings
├── tasks/           # Main application
│   ├── models.py    # Data models
│   ├── views.py     # View logic
│   ├── forms.py     # Forms
│   └── templates/   # HTML templates
├── media/           # User uploaded files
├── staticfiles/     # Collected static files
└── manage.py        # Django management script
```

## Development

For local development, the app automatically uses SQLite. For production, create a `.env` file with MySQL configuration.

## License

[Your License Here]

