#!/usr/bin/env python3
"""
Setup script for the Cattle Monitoring Platform
"""
import os
import sys
import subprocess
import platform
from pathlib import Path

def run_command(command, cwd=None, shell=True):
    """Run a command and return the result"""
    try:
        result = subprocess.run(
            command, 
            cwd=cwd, 
            shell=shell, 
            check=True, 
            capture_output=True, 
            text=True
        )
        return True, result.stdout
    except subprocess.CalledProcessError as e:
        return False, e.stderr

def check_python_version():
    """Check if Python version is compatible"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("❌ Python 3.8 or higher is required")
        return False
    print(f"✅ Python {version.major}.{version.minor}.{version.micro} detected")
    return True

def check_node_version():
    """Check if Node.js is installed and compatible"""
    success, output = run_command("node --version")
    if not success:
        print("❌ Node.js is not installed. Please install Node.js 16+ from https://nodejs.org/")
        return False
    
    version = output.strip().replace('v', '')
    major_version = int(version.split('.')[0])
    if major_version < 16:
        print(f"❌ Node.js {major_version} detected. Node.js 16+ is required")
        return False
    
    print(f"✅ Node.js {version} detected")
    return True

def setup_backend():
    """Setup the backend environment"""
    print("\n🔧 Setting up backend...")
    
    backend_dir = Path("backend")
    if not backend_dir.exists():
        print("❌ Backend directory not found")
        return False
    
    # Check if virtual environment exists
    venv_path = backend_dir / "venv"
    if not venv_path.exists():
        print("Creating virtual environment...")
        success, output = run_command(f"python -m venv venv", cwd=backend_dir)
        if not success:
            print(f"❌ Failed to create virtual environment: {output}")
            return False
        print("✅ Virtual environment created")
    
    # Determine activation script based on OS
    if platform.system() == "Windows":
        activate_script = venv_path / "Scripts" / "activate.bat"
        pip_path = venv_path / "Scripts" / "pip.exe"
        python_path = venv_path / "Scripts" / "python.exe"
    else:
        activate_script = venv_path / "bin" / "activate"
        pip_path = venv_path / "bin" / "pip"
        python_path = venv_path / "bin" / "python"
    
    # Install requirements
    print("Installing Python dependencies...")
    success, output = run_command(f'"{pip_path}" install -r requirements.txt', cwd=backend_dir)
    if not success:
        print(f"❌ Failed to install requirements: {output}")
        return False
    print("✅ Backend dependencies installed")
    
    return True

def setup_frontend():
    """Setup the frontend environment"""
    print("\n🔧 Setting up frontend...")
    
    frontend_dir = Path("frontend")
    if not frontend_dir.exists():
        print("❌ Frontend directory not found")
        return False
    
    # Install npm dependencies
    print("Installing npm dependencies...")
    success, output = run_command("npm install", cwd=frontend_dir)
    if not success:
        print(f"❌ Failed to install npm dependencies: {output}")
        return False
    print("✅ Frontend dependencies installed")
    
    return True

def create_startup_scripts():
    """Create startup scripts for easy development"""
    print("\n📝 Creating startup scripts...")
    
    # Create backend startup script
    if platform.system() == "Windows":
        backend_script = """@echo off
echo Starting Cattle Monitoring Platform Backend...
cd backend
call venv\\Scripts\\activate.bat
python run_server.py
pause
"""
        with open("start_backend.bat", "w") as f:
            f.write(backend_script)
        
        # Create frontend startup script
        frontend_script = """@echo off
echo Starting Cattle Monitoring Platform Frontend...
cd frontend
npm start
pause
"""
        with open("start_frontend.bat", "w") as f:
            f.write(frontend_script)
        
        # Create combined startup script
        combined_script = """@echo off
echo Starting Cattle Monitoring Platform...
echo.
echo Backend will start on http://localhost:8000
echo Frontend will start on http://localhost:3000
echo.
echo Press Ctrl+C to stop both servers
echo.
start "Backend Server" cmd /k "cd backend && call venv\\Scripts\\activate.bat && python run_server.py"
timeout /t 3 /nobreak >nul
start "Frontend Server" cmd /k "cd frontend && npm start"
"""
        with open("start_platform.bat", "w") as f:
            f.write(combined_script)
    else:
        # Unix-like systems
        backend_script = """#!/bin/bash
echo "Starting Cattle Monitoring Platform Backend..."
cd backend
source venv/bin/activate
python run_server.py
"""
        with open("start_backend.sh", "w") as f:
            f.write(backend_script)
        os.chmod("start_backend.sh", 0o755)
        
        # Create frontend startup script
        frontend_script = """#!/bin/bash
echo "Starting Cattle Monitoring Platform Frontend..."
cd frontend
npm start
"""
        with open("start_frontend.sh", "w") as f:
            f.write(frontend_script)
        os.chmod("start_frontend.sh", 0o755)
        
        # Create combined startup script
        combined_script = """#!/bin/bash
echo "Starting Cattle Monitoring Platform..."
echo ""
echo "Backend will start on http://localhost:8000"
echo "Frontend will start on http://localhost:3000"
echo ""
echo "Press Ctrl+C to stop both servers"
echo ""
cd backend && source venv/bin/activate && python run_server.py &
cd ../frontend && npm start &
wait
"""
        with open("start_platform.sh", "w") as f:
            f.write(combined_script)
        os.chmod("start_platform.sh", 0o755)
    
    print("✅ Startup scripts created")
    return True

def main():
    """Main setup function"""
    print("🐄 Cattle Monitoring Platform Setup")
    print("=" * 50)
    
    # Check system requirements
    if not check_python_version():
        return False
    
    if not check_node_version():
        return False
    
    # Setup backend
    if not setup_backend():
        print("\n❌ Backend setup failed")
        return False
    
    # Setup frontend
    if not setup_frontend():
        print("\n❌ Frontend setup failed")
        return False
    
    # Create startup scripts
    if not create_startup_scripts():
        print("\n❌ Failed to create startup scripts")
        return False
    
    print("\n🎉 Setup completed successfully!")
    print("\n" + "=" * 50)
    print("Next steps:")
    print("1. Start the platform:")
    if platform.system() == "Windows":
        print("   - Double-click 'start_platform.bat' to start both servers")
        print("   - Or run 'start_backend.bat' and 'start_frontend.bat' separately")
    else:
        print("   - Run './start_platform.sh' to start both servers")
        print("   - Or run './start_backend.sh' and './start_frontend.sh' separately")
    print("2. Open your browser and go to:")
    print("   - Frontend: http://localhost:3000")
    print("   - Backend API: http://localhost:8000")
    print("   - API Documentation: http://localhost:8000/docs")
    print("\n📚 For more information, see README.md")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
