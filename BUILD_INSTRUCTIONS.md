# Enhanced Git Automation Tool - Build Instructions

## Quick Build (Recommended)

Run the automated build script:
```bash
python build_exe.py
```

This will:
- Check and install dependencies
- Build the executable
- Create a portable package

## Manual Build

If you prefer to build manually:

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Build Executable
```bash
pyinstaller --onefile --windowed --name=EnhancedGitAutomation enhanced_git_automation.py
```

### 3. Find Your Executable
The executable will be created in: `dist/EnhancedGitAutomation.exe`

## Build Options

### Basic Build
```bash
pyinstaller --onefile enhanced_git_automation.py
```

### With Console (for debugging)
```bash
pyinstaller --onefile --console enhanced_git_automation.py
```

### With Custom Icon
Create an `icon.ico` file and run:
```bash
pyinstaller --onefile --windowed --icon=icon.ico --name=EnhancedGitAutomation enhanced_git_automation.py
```

## Distribution

After building, you can distribute:
1. **Single Executable**: `dist/EnhancedGitAutomation.exe`
2. **Portable Package**: `EnhancedGitAutomation_Portable/` folder

## Requirements for End Users

- Windows 10 or later
- Git must be installed and in PATH
- No Python installation required (standalone executable)

## Troubleshooting

### Build Issues
- Ensure Python 3.7+ is installed
- Install Visual Studio Build Tools if needed
- Run as Administrator if permission issues occur

### Runtime Issues
- Verify Git is installed and accessible
- Check Windows Defender isn't blocking the executable
- Run as Administrator if Git operations fail

### Large File Size
The executable may be 15-25MB due to:
- Python runtime inclusion
- tkinter GUI library
- Standard library modules

This is normal for standalone Python executables.