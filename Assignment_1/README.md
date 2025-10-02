# React + FastAPI Items Manager

A full-stack web application built with React frontend and FastAPI backend for managing a list of items.

## Project Structure

```
Assignment_1/
├── backend/
│   ├── main.py              # FastAPI application
│   └── requirements.txt     # Python dependencies
└── frontend/
    ├── src/
    │   ├── App.jsx         # Main React component
    │   ├── App.css         # Styling
    │   ├── main.jsx        # React entry point
    │   └── components/
    │       ├── ItemList.jsx    # Display items component
    │       └── AddItemForm.jsx # Add items component
    ├── package.json        # Node dependencies
    ├── vite.config.js      # Vite configuration
    └── index.html          # HTML template
```

## Setup Instructions

### Backend Setup (FastAPI)

1. Navigate to the backend directory:
   ```bash
   cd Assignment_1/backend
   ```

2. Create a Python virtual environment:
   ```bash
   python -m venv venv
   ```

3. Activate the virtual environment:
   - On Windows:
     ```bash
     venv\Scripts\activate
     ```
   - On macOS/Linux:
     ```bash
     source venv/bin/activate
     ```

4. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

5. Run the FastAPI server:
   ```bash
   python main.py
   ```
   
   The backend will be available at: http://127.0.0.1:8000

### Frontend Setup (React)

1. Navigate to the frontend directory:
   ```bash
   cd Assignment_1/frontend
   ```

2. Install Node.js dependencies:
   ```bash
   npm install
   ```

3. Start the development server:
   ```bash
   npm run dev
   ```
   
   The frontend will be available at: http://127.0.0.1:5173

## Features

- ✅ Display list of items fetched from FastAPI
- ✅ Add new items via form submission
- ✅ Real-time UI updates without page refresh
- ✅ Error handling and loading states
- ✅ Delete items (bonus feature)
- ✅ Responsive design with modern styling
- ✅ Form validation and controlled inputs

## API Endpoints

- `GET /items` - Retrieve all items
- `POST /items` - Create a new item (requires `{"name": "string"}`)
- `DELETE /items/{id}` - Delete an item by ID (bonus feature)

## Technologies Used

- **Backend**: FastAPI, Python, Uvicorn
- **Frontend**: React, Vite, JavaScript
- **Styling**: Custom CSS with modern design
- **State Management**: React Hooks (useState, useEffect)