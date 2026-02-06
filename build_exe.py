#!/usr/bin/env python3
"""
Build script for Enhanced Git Automation Tool
Creates standalone executable using PyInstaller
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

def check_dependencies():
    """Check if required dependencies are installed"""
    print("Checking dependencies...")
    
    try:
        import PyInstaller
        print(f"[OK] PyInstaller found: {PyInstaller.__version__}")
    except ImportError:
        print("[ERROR] PyInstaller not found. Installing...")
        subprocess.run([sys.executable, "-m", "pip", "install", "pyinstaller==5.13.2"])
        print("[OK] PyInstaller installed")
        
    try:
        import tkinter
        print("[OK] tkinter available")
    except ImportError:
        print("[ERROR] tkinter not found. Please install Python with tkinter support")
        return False
        
    return True

def build_executable():
    """Build the executable using PyInstaller"""
    print("\nBuilding executable...")
    
    # Get current directory
    current_dir = Path.cwd()
    script_path = current_dir / "enhanced_git_automation.py"
    
    if not script_path.exists():
        print(f"[ERROR] Script not found: {script_path}")
        return False
        
    # PyInstaller options
    options = [
        "--onefile",                    # Create single executable
        "--windowed",                   # Run as GUI application (no console)
        "--name=EnhancedGitAutomation", # Executable name
        "--icon=icon.ico",              # Icon file (optional)
        "--add-data=*.json;.",          # Include config files
        "--clean",                      # Clean temporary files
        "--noconfirm",                  # Overwrite existing files
        str(script_path)
    ]
    
    # Check if icon exists, remove icon option if not found
    icon_path = current_dir / "icon.ico"
    if not icon_path.exists():
        options = [opt for opt in options if not opt.startswith("--icon")]
        print("Note: No icon.ico found, using default icon")
    
    # Build command
    cmd = [sys.executable, "-m", "PyInstaller"] + options
    
    print(f"Running: {' '.join(cmd)}")
    
    try:
        result = subprocess.run(cmd, cwd=current_dir, capture_output=True, text=True)
        
        if result.returncode == 0:
            print("[OK] Build successful!")
            
            # Check if executable was created
            dist_dir = current_dir / "dist"
            exe_path = dist_dir / "EnhancedGitAutomation.exe"
            
            if exe_path.exists():
                print(f"[OK] Executable created: {exe_path}")
                print(f"  Size: {exe_path.stat().st_size / (1024*1024):.1f} MB")
                return True
            else:
                print("[ERROR] Executable not found after build")
                return False
        else:
            print("[ERROR] Build failed")
            print("STDOUT:", result.stdout)
            print("STDERR:", result.stderr)
            return False
            
    except Exception as e:
        print(f"[ERROR] Build error: {str(e)}")
        return False

def create_portable_package():
    """Create a portable package with executable and dependencies"""
    print("\nCreating portable package...")
    
    current_dir = Path.cwd()
    dist_dir = current_dir / "dist"
    package_dir = current_dir / "EnhancedGitAutomation_Portable"
    
    # Create package directory
    if package_dir.exists():
        shutil.rmtree(package_dir)
    package_dir.mkdir()
    
    # Copy executable
    exe_source = dist_dir / "EnhancedGitAutomation.exe"
    exe_dest = package_dir / "EnhancedGitAutomation.exe"
    
    if exe_source.exists():
        shutil.copy2(exe_source, exe_dest)
        print(f"[OK] Executable copied to package")
    else:
        print("[ERROR] Executable not found")
        return False
    
    # Create README for portable package
    readme_content = """# Enhanced Git Automation Tool - Portable Version

## Usage
1. Double-click `EnhancedGitAutomation.exe` to start the application
2. No installation required - runs directly from this folder

## Features
- **Main Automation**: Commit, push, auto-commit functionality
- **Folder Management**: Select and manage working directories
- **Git Init**: Initialize new repositories
- **Git Restore**: Restore files and discard changes

## Configuration
- Configuration is saved in `enhanced_git_config.json` in the same directory
- The file will be created automatically on first run

## Requirements
- Windows 10 or later
- Git must be installed and available in PATH

## Troubleshooting
- If the application doesn't start, ensure Git is installed
- Check that Git is accessible from command line: `git --version`

Created with Enhanced Git Automation Tool
"""
    
    readme_path = package_dir / "README.txt"
    with open(readme_path, 'w', encoding='utf-8') as f:
        f.write(readme_content)
    
    print("[OK] Portable package created successfully")
    print(f"  Location: {package_dir}")
    return True

def main():
    """Main build process"""
    print("=== Enhanced Git Automation Tool - Build Script ===")
    print(f"Working directory: {Path.cwd()}")
    
    # Step 1: Check dependencies
    if not check_dependencies():
        print("[ERROR] Dependency check failed")
        return False
    
    # Step 2: Build executable
    if not build_executable():
        print("[ERROR] Build failed")
        return False
    
    # Step 3: Create portable package
    if not create_portable_package():
        print("[ERROR] Package creation failed")
        return False
    
    print("\n=== Build Complete ===")
    print("[OK] Executable: dist/EnhancedGitAutomation.exe")
    print("[OK] Portable package: EnhancedGitAutomation_Portable/")
    print("\nYou can now distribute the portable package or run the executable directly!")
    
    return True

if __name__ == "__main__":
    try:
        success = main()
        if success:
            input("\nPress Enter to exit...")
        else:
            input("\nBuild failed. Press Enter to exit...")
            sys.exit(1)
    except KeyboardInterrupt:
        print("\nBuild interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\nUnexpected error: {str(e)}")
        input("Press Enter to exit...")
        sys.exit(1)