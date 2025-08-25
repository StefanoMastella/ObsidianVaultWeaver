# PRD - VaultWeaver GUI (Minimalist Version)

## Objective
Simple executable to export .canvas/.md files from Obsidian with their dependencies.

## Features

### Main Interface
- Field 1: Select .canvas or .md file
- Field 2: Select destination folder
- Button: "Export"
- Simple progress bar

### Behavior
1. User selects source file
2. User selects destination folder
3. Clicks "Export"
4. Application processes and copies files
5. Shows "Completed" or error
6. User closes the program

## Technology
- **Python + Tkinter** (native interface)
- **PyInstaller** (generate executable)

## Simple Structure
```
VaultWeaver_GUI/
├── vaultweaver_gui.py  # Single file with everything
├── canvas2others_converter_2.py  # Existing algorithm
└── build.py  # Script to generate .exe
```

## Interface
```
┌─────────────────────────────────┐
│ VaultWeaver                     │
├─────────────────────────────────┤
│ File: [_____________] [...]     │
│ Destination: [_______] [...]    │
│                                 │
│ [████████████████████████] 85%  │
│                                 │
│         [Export]                │
└─────────────────────────────────┘
```
**Size:** 400x150px fixed

## Executable
**Command:**
```bash
pyinstaller --onefile --windowed vaultweaver_gui.py
```
**Result:** VaultWeaver.exe (~15MB)

## Development
1. Create simple GUI (1 Python file)
2. Integrate existing algorithm
3. Generate executable
4. Test and use

**Estimated time:** 2-3 hours