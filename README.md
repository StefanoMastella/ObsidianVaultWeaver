# 🧙‍♂️ VaultWeaver

> **Simple tool to export Obsidian Canvas and Markdown files with all their dependencies** 📦

## 🎯 What it does

VaultWeaver automatically finds and exports all files referenced in your Obsidian Canvas or Markdown files. No more missing links or broken references when sharing your work!

## 🚀 Quick Start

### Option 1: Run from Source (Recommended)
```bash
# 1. Install Python 3.7+ if you haven't already
# 2. Navigate to the project folder
# 3. Run the application
python vaultweaver_gui.py
```

**Why source code?** ✅ Works on any machine with Python | ✅ No compatibility issues | ✅ Easy to modify

### Option 2: Use the Executable (Bonus)
> ⚠️ **Note**: The `.exe` file may not work on all machines due to Windows dependencies and antivirus software. Use source code for better compatibility.

1. **Try** `VaultWeaver.exe` from the `dist/` folder
2. If it doesn't work, use Option 1 instead

## 📋 How to Use

### Step-by-Step Guide

1. **🎯 Launch VaultWeaver**
   - Run `VaultWeaver.exe` or `python vaultweaver_gui.py`

2. **📁 Select Source File**
   - Click the `...` button next to "File:"
   - Choose your `.canvas` or `.md` file from your Obsidian vault

3. **📂 Choose Destination**
   - Click the `...` button next to "Destination:"
   - Select where you want to export your files

4. **🚀 Export**
   - Click the "Export" button
   - Watch the progress bar fill up
   - Done! Your files are exported with all dependencies

### 📊 What Gets Exported

- ✅ Your selected Canvas/Markdown file
- ✅ All referenced files (images, documents, etc.)
- ✅ All linked Canvas and Markdown files
- ✅ Files referenced in those files (recursive)
- ✅ Proper folder structure maintained

## 🛠️ For Developers

### Requirements
```bash
# Python 3.7+ required
# No additional dependencies needed - uses built-in libraries only!
```

### Build Executable (Optional)
```bash
# Install PyInstaller first
pip install pyinstaller

# Build the executable
python build.py
```

> **Note**: Executables may have compatibility issues across different Windows versions and antivirus software. Source code is more reliable for distribution.

### Project Structure
```
VaultWeaver_GUI/
├── 📄 vaultweaver_gui.py          # Main GUI application
├── 🔧 canvas2others_converter_2.py # Core export logic
├── 🏗️ build.py                    # Build script for executable
├── 📚 README.md                   # This file
├── 📋 PRODUCT_REQUIREMENTS.md     # Product specifications
├── 🔬 TECHNICAL_DOCUMENTATION.md  # Technical details
└── 📦 dist/VaultWeaver.exe        # Ready-to-use executable
```

## 🎨 Features

- **🖱️ Simple GUI** - Just point, click, and export
- **🔍 Smart Detection** - Automatically finds all dependencies
- **📁 Organized Output** - Maintains folder structure
- **⚡ Fast Processing** - Efficient file copying
- **🛡️ Safe Operation** - Never modifies your original vault
- **📱 Portable** - Single executable, no installation needed

## 🤝 Use Cases

- **📤 Share Projects** - Export a Canvas with all related files
- **💾 Backup Specific Content** - Create focused backups
- **🔄 Migrate Content** - Move projects between vaults
- **👥 Collaborate** - Share complete project folders

## ⚠️ Important Notes

- **🔒 Read-Only** - VaultWeaver never modifies your original vault
- **🌐 Local Links Only** - Web URLs (http/https) are not downloaded
- **📁 Vault Detection** - Automatically finds your vault root (looks for `.obsidian` folder)
- **🔄 Dependency Chain** - Follows links recursively to get everything

## 🐛 Troubleshooting

**Executable won't run?**
- Try running from source code instead: `python vaultweaver_gui.py`
- Windows Defender or antivirus may block unknown executables
- Different Windows versions may have compatibility issues
- **Solution**: Use the source code - it's more reliable!

**File not found errors?**
- Make sure your Obsidian vault structure is intact
- Check that linked files actually exist

**Permission errors?**
- Run as administrator if needed
- Check destination folder permissions

**Missing files in export?**
- VaultWeaver only follows explicit links
- Web URLs are not downloaded

**Python not found?**
- Install Python 3.7+ from [python.org](https://python.org)
- Make sure Python is added to your system PATH

## 📄 License

Free to use and modify. Built with ❤️ for the Obsidian community.

---

**Made with 🧙‍♂️ magic and ☕ coffee**