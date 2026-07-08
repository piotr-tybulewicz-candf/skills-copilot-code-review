# Mergington High School Activities API

A super simple FastAPI application that allows students to view and sign up for extracurricular activities.

## Features

- View all available extracurricular activities
- Sign up for activities
- Display active announcements from the database
- Manage announcements (create, edit, delete) for signed-in staff

## Getting Started

1. Install the dependencies:

   ```
   pip install fastapi uvicorn
   ```

2. Run the application:

   ```
   python app.py
   ```

3. Open your browser and go to:
   - API documentation: http://localhost:8000/docs
   - Alternative documentation: http://localhost:8000/redoc

## API Endpoints

| Method | Endpoint | Description |
| ------ | -------- | ----------- |
| GET | `/activities` | Get all activities with optional day/time filters |
| GET | `/activities/days` | Get all days with scheduled activities |
| POST | `/activities/{activity_name}/signup?email=student@mergington.edu&teacher_username=teacher` | Sign up a student for an activity (teacher required) |
| POST | `/activities/{activity_name}/unregister?email=student@mergington.edu&teacher_username=teacher` | Remove a student from an activity (teacher required) |
| POST | `/auth/login?username=teacher&password=secret` | Authenticate a teacher/admin account |
| GET | `/auth/check-session?username=teacher` | Validate a signed-in user |
| GET | `/announcements?active_only=true` | Get active, non-expired announcements |
| GET | `/announcements?active_only=false&teacher_username=teacher` | Get all announcements (teacher required) |
| POST | `/announcements?teacher_username=teacher` | Create an announcement with `message`, `expiration_date`, and optional `start_date` |
| PUT | `/announcements/{announcement_id}?teacher_username=teacher` | Update an existing announcement |
| DELETE | `/announcements/{announcement_id}?teacher_username=teacher` | Delete an announcement |

## Data Model

The application uses a simple data model with meaningful identifiers:

1. **Activities** - Uses activity name as identifier:

   - Description
   - Schedule
   - Maximum number of participants allowed
   - List of student emails who are signed up

2. **Students** - Uses email as identifier:
   - Name
   - Grade level

Data is stored in MongoDB. The app seeds sample activities, teacher accounts, and an example announcement when collections are empty.
