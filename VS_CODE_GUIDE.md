# VS Code Development Guide

## Image/Video Leak Detection System - VS Code Setup

This guide helps you get started with developing the Image/Video Leak Detection System using VS Code.

## 🚀 Quick Start

### 1. Open the Project
- Open VS Code
- Use `File > Open Workspace from File...`
- Select `image-leak-detector.code-workspace`

### 2. Install Recommended Extensions
VS Code will prompt you to install recommended extensions. Click "Install All" or install them manually:

**Essential Extensions:**
- `ms-python.python` - Python support
- `ms-python.pylint` - Python linting
- `ms-python.black-formatter` - Python code formatting
- `esbenp.prettier-vscode` - Frontend code formatting
- `dbaeumer.vscode-eslint` - JavaScript/TypeScript linting
- `ms-vscode.vscode-typescript-next` - TypeScript support
- `rangav.vscode-thunder-client` - API testing

### 3. Setup Dependencies
Press `Ctrl+Shift+P` and run:
- Task: `🔧 Setup Project` - This will install all dependencies for both frontend and backend

## 🏗️ Development Workflow

### Running the Servers

#### Option 1: Use VS Code Tasks (Recommended)
1. Press `Ctrl+Shift+P`
2. Type "Tasks: Run Task"
3. Select `🚀 Start Development Servers`

This will start both backend and frontend servers in separate terminals.

#### Option 2: Use Debug/Run Configuration
1. Go to Run and Debug panel (`Ctrl+Shift+D`)
2. Select `🐍 FastAPI Backend (Development)` from dropdown
3. Press `F5` to start debugging

#### Option 3: Manual Terminal Commands
```bash
# Backend (in backend directory)
python -m uvicorn server:app --host 127.0.0.1 --port 8000 --reload

# Frontend (in frontend directory)
npm start
```

### 🔧 Available Tasks

Access tasks via `Ctrl+Shift+P` → "Tasks: Run Task":

- **🚀 Start Development Servers** - Start both frontend and backend
- **📦 Install Backend Dependencies** - Install Python packages
- **📦 Install Frontend Dependencies** - Install npm packages
- **🔧 Setup Project** - Install all dependencies
- **🧪 Test Backend** - Run Python tests
- **🧪 Test Frontend** - Run React tests
- **🎨 Format Backend Code** - Format Python code with Black
- **🎨 Format Frontend Code** - Format frontend code with Prettier
- **🔍 Check Backend Health** - Test if backend is running
- **🛑 Stop All Servers** - Kill all running servers
- **🚀 Build Frontend for Production** - Create production build

### 🐛 Debugging

#### Backend Debugging
1. Open a Python file in the backend
2. Set breakpoints by clicking left of line numbers
3. Press `F5` or go to Run & Debug panel
4. Select `🐍 FastAPI Backend (Development)`
5. The debugger will start and stop at your breakpoints

#### Available Debug Configurations:
- **🐍 FastAPI Backend (Development)** - Debug with auto-reload
- **🐍 FastAPI Backend (Production)** - Debug production mode
- **🔧 Minimal Server (Debug)** - Debug minimal server version
- **🧪 Test Server** - Debug test server
- **🧪 Run Backend Tests** - Debug pytest tests
- **🔍 Debug Current Python File** - Debug currently open Python file

## 📁 Project Structure

```
image-project/
├── 🏠 Project Root/
│   ├── VS_CODE_GUIDE.md          # This file
│   ├── image-leak-detector.code-workspace
│   └── README.md
├── 🔧 Backend (FastAPI)/
│   ├── server.py                 # Main FastAPI server
│   ├── minimal_server.py         # Lightweight server for debugging
│   ├── requirements.txt          # Python dependencies
│   └── tests/                    # Backend tests
└── 🎨 Frontend (React)/
    ├── package.json              # Frontend dependencies
    ├── src/                      # React source code
    └── public/                   # Static files
```

## 🌐 Endpoints & URLs

### Backend API (Port 8000)
- **Main App**: http://127.0.0.1:8000/
- **API Docs**: http://127.0.0.1:8000/docs
- **Health Check**: http://127.0.0.1:8000/health
- **System Status**: http://127.0.0.1:8000/api/v1/system/status

### Frontend App (Port 3000)
- **React App**: http://127.0.0.1:3000/

## ⚙️ Settings & Configuration

### Python Settings
- **Interpreter**: Auto-detected system Python
- **Linting**: Pylint enabled
- **Formatting**: Black (88 character line length)
- **Type Checking**: Basic mode

### TypeScript/React Settings
- **Auto imports**: Enabled
- **ESLint**: Enabled for frontend folder
- **Prettier**: Configured for frontend formatting

### Editor Settings
- **Format on Save**: Enabled
- **Auto organize imports**: Enabled
- **Auto fix ESLint issues**: Enabled

## 🧪 Testing

### Backend Tests
```bash
# Run all backend tests
python -m pytest tests/ -v

# Run with coverage
python -m pytest tests/ --cov=. --cov-report=html
```

### Frontend Tests
```bash
# Run frontend tests
npm test

# Run tests without watch mode
npm test -- --watchAll=false
```

## 📦 Package Management

### Backend Dependencies
Add new Python packages to `backend/requirements.txt` then run:
```bash
pip install -r requirements.txt
```

### Frontend Dependencies
```bash
# Add new packages
npm install package-name

# Install all dependencies
npm install
```

## 🔥 Hot Reload

Both servers support hot reload:
- **Backend**: Uvicorn auto-reloads on Python file changes
- **Frontend**: React development server auto-reloads on file changes

## 💡 Tips & Tricks

### 1. Multi-Terminal Workflow
- Use `Ctrl+Shift+`` to open terminal
- Use terminal dropdown to switch between backend/frontend terminals

### 2. Quick File Navigation
- `Ctrl+P` - Quick file search
- `Ctrl+Shift+F` - Search in files
- `Ctrl+G` - Go to line

### 3. Code Formatting
- `Alt+Shift+F` - Format current file
- `Ctrl+Shift+P` → "Format Document" for manual formatting

### 4. Debugging Tips
- Use `console.log()` in frontend, `print()` or `logger.info()` in backend
- Set conditional breakpoints by right-clicking breakpoint
- Use Debug Console to evaluate expressions

### 5. Extension Recommendations
VS Code will automatically suggest installing recommended extensions when you open the workspace.

## 🚨 Troubleshooting

### Backend Won't Start
1. Check if Python dependencies are installed: `pip list`
2. Verify you're in the backend directory
3. Check if port 8000 is already in use: `netstat -an | findstr :8000`

### Frontend Won't Start
1. Check if node_modules exists: `ls frontend/node_modules`
2. Try deleting node_modules and reinstalling: `rm -rf node_modules && npm install`
3. Check if port 3000 is available

### Extensions Not Working
1. Reload VS Code window: `Ctrl+Shift+P` → "Reload Window"
2. Check extension log: Go to Output panel, select extension from dropdown

### Python Interpreter Issues
1. `Ctrl+Shift+P` → "Python: Select Interpreter"
2. Choose the correct Python version
3. Restart VS Code

## 📚 Additional Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [React Documentation](https://reactjs.org/docs/)
- [VS Code Python Tutorial](https://code.visualstudio.com/docs/python/python-tutorial)
- [VS Code TypeScript Tutorial](https://code.visualstudio.com/docs/typescript/typescript-tutorial)

---

Happy coding! 🎉