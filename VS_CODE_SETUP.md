# 🚀 Running Image/Video Leak Detection System in VS Code

## 📂 **Method 1: VS Code Integrated Terminal (Recommended)**

### **Step 1: Open Project in VS Code**
```bash
# Open VS Code in project directory
cd C:\Users\Asus\Documents\image-project
code .
```

### **Step 2: Open Integrated Terminals**
1. In VS Code, press `Ctrl + Shift + `` (backtick) to open terminal
2. Click the **"+"** button to create a new terminal
3. You should now have 2 terminal tabs

### **Step 3: Run Backend (Terminal 1)**
```bash
# In first terminal tab
cd backend
python server.py
```

### **Step 4: Run Frontend (Terminal 2)**
```bash
# In second terminal tab (click the + to create new)
cd frontend
npm start
```

---

## 💻 **Method 2: Separate PowerShell Windows**

### **Open Two PowerShell Windows:**

#### **PowerShell Window 1 - Backend:**
```powershell
# Open PowerShell as Administrator (optional but recommended)
cd C:\Users\Asus\Documents\image-project\backend
python server.py
```

#### **PowerShell Window 2 - Frontend:**
```powershell
# Open another PowerShell window
cd C:\Users\Asus\Documents\image-project\frontend
npm start
```

---

## ⚙️ **Method 3: VS Code Tasks (Advanced)**

### **Create VS Code Tasks for One-Click Start**

Create `.vscode/tasks.json` in your project:

```json
{
    "version": "2.0.0",
    "tasks": [
        {
            "label": "Start Backend",
            "type": "shell",
            "command": "python",
            "args": ["server.py"],
            "options": {
                "cwd": "${workspaceFolder}/backend"
            },
            "group": "build",
            "presentation": {
                "echo": true,
                "reveal": "always",
                "panel": "new"
            },
            "problemMatcher": []
        },
        {
            "label": "Start Frontend",
            "type": "shell",
            "command": "npm",
            "args": ["start"],
            "options": {
                "cwd": "${workspaceFolder}/frontend"
            },
            "group": "build",
            "presentation": {
                "echo": true,
                "reveal": "always",
                "panel": "new"
            },
            "problemMatcher": []
        },
        {
            "label": "Start Both Servers",
            "dependsOrder": "parallel",
            "dependsOn": [
                "Start Backend",
                "Start Frontend"
            ],
            "group": {
                "kind": "build",
                "isDefault": true
            }
        }
    ]
}
```

**To use VS Code Tasks:**
1. Press `Ctrl + Shift + P`
2. Type "Tasks: Run Task"
3. Select "Start Both Servers"

---

## 🎯 **Method 4: Create Desktop Shortcuts**

### **Backend Shortcut:**
1. Right-click on Desktop → New → Shortcut
2. Target: `powershell.exe -NoExit -Command "cd 'C:\Users\Asus\Documents\image-project\backend'; python server.py"`
3. Name: "Start Backend Server"

### **Frontend Shortcut:**
1. Right-click on Desktop → New → Shortcut
2. Target: `powershell.exe -NoExit -Command "cd 'C:\Users\Asus\Documents\image-project\frontend'; npm start"`
3. Name: "Start Frontend Server"

---

## 🔧 **Quick Commands Reference**

### **For PowerShell/Command Line:**

#### **Start Backend:**
```powershell
cd C:\Users\Asus\Documents\image-project\backend
python server.py
```

#### **Start Frontend:**
```powershell
cd C:\Users\Asus\Documents\image-project\frontend  
npm start
```

#### **Check if servers are running:**
```powershell
# Check backend (should show port 8000)
netstat -ano | findstr :8000

# Check frontend (should show port 3000)  
netstat -ano | findstr :3000
```

#### **Stop servers:**
- Press `Ctrl + C` in each terminal window

---

## 📋 **VS Code Extensions (Recommended)**

Install these VS Code extensions for better development experience:

1. **Python** - Python language support
2. **ES7+ React/Redux/React-Native snippets** - React development
3. **Prettier - Code formatter** - Auto-format code
4. **Auto Rename Tag** - HTML/JSX tag editing
5. **GitLens** - Git integration
6. **Thunder Client** - Test API endpoints

---

## 🎨 **VS Code Workspace Setup**

### **Create VS Code Workspace File:**
Create `image-leak-detector.code-workspace`:

```json
{
    "folders": [
        {
            "name": "Backend",
            "path": "./backend"
        },
        {
            "name": "Frontend", 
            "path": "./frontend"
        },
        {
            "name": "Root",
            "path": "./"
        }
    ],
    "settings": {
        "python.defaultInterpreterPath": "python",
        "terminal.integrated.cwd": "${workspaceFolder}",
        "files.exclude": {
            "**/node_modules": true,
            "**/__pycache__": true,
            "**/.git": true
        }
    },
    "extensions": {
        "recommendations": [
            "ms-python.python",
            "ms-vscode.vscode-json",
            "esbenp.prettier-vscode",
            "bradlc.vscode-tailwindcss"
        ]
    }
}
```

---

## ⚡ **Quick Start Workflow**

### **Daily Development Routine:**

1. **Open VS Code:**
   ```bash
   cd C:\Users\Asus\Documents\image-project
   code .
   ```

2. **Start Servers** (Choose one method):
   - **Integrated Terminal**: `Ctrl + Shift + `` → run commands in 2 terminals
   - **Tasks**: `Ctrl + Shift + P` → "Tasks: Run Task" → "Start Both Servers"
   - **PowerShell**: Open 2 separate PowerShell windows

3. **Access Application:**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Docs: http://localhost:8000/docs

4. **Development:**
   - Edit files in VS Code
   - Servers auto-reload on changes
   - Test in browser

5. **Stop Servers:**
   - Press `Ctrl + C` in each terminal

---

## 🚨 **Troubleshooting**

### **Common Issues:**

#### **"Python not found":**
```powershell
# Check Python installation
python --version

# If not found, add Python to PATH or use full path
C:\Python39\python.exe server.py
```

#### **"npm not found":**
```powershell
# Check Node.js installation  
node --version
npm --version

# If not found, reinstall Node.js from nodejs.org
```

#### **Port already in use:**
```powershell
# Kill process using port 8000
netstat -ano | findstr :8000
taskkill /F /PID <PID_NUMBER>

# Kill process using port 3000
netstat -ano | findstr :3000
taskkill /F /PID <PID_NUMBER>
```

#### **VS Code terminal not opening:**
- Press `Ctrl + Shift + `` (backtick)
- Or go to Terminal → New Terminal

---

## 🎯 **Best Practices**

1. **Use VS Code Integrated Terminal** - keeps everything in one place
2. **Create Tasks** for one-click server startup
3. **Use Git** for version control
4. **Install recommended extensions** for better development experience
5. **Keep servers running** during development for auto-reload

**Now you can run and develop the application entirely within VS Code or PowerShell!** 🎉