# React + Vite

This template provides a minimal setup to get React working in Vite with HMR and some ESLint rules.

Currently, two official plugins are available:

- [@vitejs/plugin-react](https://github.com/vitejs/vite-plugin-react/blob/main/packages/plugin-react) uses [Babel](https://babeljs.io/) (or [oxc](https://oxc.rs) when used in [rolldown-vite](https://vite.dev/guide/rolldown)) for Fast Refresh
- [@vitejs/plugin-react-swc](https://github.com/vitejs/vite-plugin-react/blob/main/packages/plugin-react-swc) uses [SWC](https://swc.rs/) for Fast Refresh

## React Compiler

The React Compiler is not enabled on this template because of its impact on dev & build performances. To add it, see [this documentation](https://react.dev/learn/react-compiler/installation).

## Expanding the ESLint configuration

If you are developing a production application, we recommend using TypeScript with type-aware lint rules enabled. Check out the [TS template](https://github.com/vitejs/vite/tree/main/packages/create-vite/template-react-ts) for information on how to integrate TypeScript and [`typescript-eslint`](https://typescript-eslint.io) in your project.

## Setup and Running the Frontend

### Prerequisites
- Bun installed (https://bun.sh/)
- Backend FastAPI server running at http://localhost:8000

### Installation
Run the following command in the frontend directory:
```
bun install
```

### Development Server
Start the development server:
```
bun dev
```
The app will run on http://localhost:5173.

### Testing
Run tests with Vitest:
```
bun test
```

### Integration Notes
- The frontend integrates with the backend via API calls using Axios.
- Authentication uses cookies (withCredentials: true).
- Ensure the backend is running before testing auth flows.
- Routes: / (redirects based on auth), /login, /signup, /dashboard (protected).
