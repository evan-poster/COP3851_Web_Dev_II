# Final Project Proposal: Laser Tasks

## Project Title & Concept
Laser Tasks is a single-page application (SPA) that enhances task management with a custom workflow featuring three modes: task capturing (for creating tasks), task planning (for organizing in a hierarchical structure), and focused execution (for completing tasks). This app differentiates itself by providing a structured, mode-based flow to boost productivity, using React for the frontend, FastAPI + TortoiseORM for the backend, and Postgres for the database.

## Core Features
1. **Task Capturing Mode**: Allows users to create and input tasks via CRUD operations, enabling quick addition of new items.
2. **Task Planning Mode**: Organizes tasks in a hierarchical, self-referencing structure for better grouping and visualization.
3. **Focused Execution Mode**: Provides an interface for task completion, with tasks removed upon finishing to maintain a clean workflow.

## Frontend Structure
The SPA will use React with React Router to manage routes for each mode (e.g., /capture, /plan, /execute) as well as user-related routes. Components will handle data flow, including API calls for fetching/updating tasks, and state management via Context API or Redux for seamless navigation and user interactions.

## Backend API Plan
Endpoints include:
- CRUD for tasks: POST /tasks (create), GET /tasks (retrieve), PUT /tasks (update), DELETE /tasks (remove).
- Authentication: POST /register, POST /login, POST /logout, using session-based management for security.
- Additional endpoints as needed for mode-specific functionality.

## Database Schema
- **Users Table**: Fields include id, username, password hash.
- **Tasks Table**: Fields include id, user_id (foreign key), task_description, parent_task_id (for hierarchical relationships).
Relationships: One-to-many (users to tasks); self-referencing (tasks to sub-tasks). Tasks are deleted upon completion.

## Auth Plan
Implement session-based authentication with server-side session management (e.g., via cookies in FastAPI). Users log in/out through dedicated routes, and all task-related endpoints are secured by verifying active sessions.

## Stretch Goals
- **Projects**: A feature to group tasks beyond the hierarchical structure for alternative planning.
- **Contextual Tags**: Tags to indicate which context tasks can be worked in. Filters focus mode for those specific tasks (ie. work, home, phone calls, etc.)
- **History**: Track completed tasks instead of deleting them, allowing users to review past activities.
