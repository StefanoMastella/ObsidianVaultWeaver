# Technical Documentation - VaultWeaver

## Overview
Algorithm for extracting and exporting files from Obsidian Vault with automatic dependency resolution, focused on `.canvas` and `.md` files.

## System Architecture

### 1. Reference Extraction

#### `extract_canvas_files(canvas_path)`
- **Input**: Path to `.canvas` file
- **Processing**: 
  - JSON parsing of canvas file
  - Extracts references from `file` and `link` type nodes
  - Processes wiki links `[[]]` in text nodes
  - Filters URLs (http/https)
- **Output**: List of referenced file paths

#### `extract_md_files(md_path)`
- **Input**: Path to `.md` file
- **Processing**:
  - Regex for wiki links: `\[\[(.*?)(?:\|.*?)?\]\]`
  - Regex for markdown links: `!\[.*?\]\((.*?)\)`
  - Extension normalization (.md)
- **Output**: List of referenced files

### 2. Dependency Resolution

#### `resolve_dependencies(vault_path, initial_files)`
**Breadth-First Search (BFS) Algorithm**:
1. Initialize sets: `to_process`, `processed`, `dependencies`
2. **Main loop**:
   - Remove file from `to_process`
   - Add to `processed`
   - Check file existence
   - If not exists: search in vault with `find_file_in_vault()`
   - Extract references based on extension (.canvas/.md)
   - Add new unprocessed references
3. **Result**: Complete set of transitive dependencies

#### `find_file_in_vault(vault_path, filename)`
- **Strategy**: Recursive search with `os.walk()`
- **Return**: Relative path if found, `None` otherwise

### 3. Copy System

#### `copy_files(vault_path, output_path, files_to_copy)`
- **Operations**:
  - Automatic directory creation (`os.makedirs`)
  - Copy with metadata preservation (`shutil.copy2`)
  - Permission error handling
  - Log of ignored files

### 4. User Interface

#### Selection Functions:
- `select_subvault()`: Interactive subfolder selection
- `select_canvas_files()`: Multiple canvas file selection

## Main Execution Flow

```
1. Path definition (vault_path, output_path)
2. Initial canvas file specification
3. Existence validation
4. Dependency resolution (BFS)
5. File copying with error handling
6. Completion report
```

## Technical Features

### Regex Patterns Used
- **Wiki Links**: `\[\[(.*?)(?:\|.*?)?\]\]`
- **Markdown Images**: `!\[.*?\]\((.*?)\)`

### Error Handling
- Files not found: alternative search in vault
- Permission denied: log and continue
- Invalid inputs: validation and re-prompt

### Optimizations
- Use of `set()` to avoid duplicates
- Path normalization with `os.path.normpath()`
- Efficient search with early termination

## Limitations
- Does not process HTTP/HTTPS links
- Dependent on Obsidian Canvas specific JSON structure
- File search by name (not by full path)

## Use Cases
- Export vault subsets
- Backup specific projects
- Content migration with preserved dependencies