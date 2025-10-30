import os
import json
import re
import shutil

def extract_canvas_files(canvas_path):
    with open(canvas_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
        files = []
        
        # Process file and link nodes
        for node in data.get('nodes', []):
            if node.get('type') == 'file':
                file_path = node.get('file')
            elif node.get('type') == 'link':
                file_path = node.get('path')
            else:
                file_path = None
            
            if file_path and not file_path.startswith(('http:', 'https:')):  # Skip URLs
                files.append(file_path)
        
        # Process [[wiki links]] in text nodes
        for node in data.get('nodes', []):
            if node.get('type') == 'text':
                text_content = node.get('text', '')
                # Find [[link]] or [[link|alias]] patterns
                wiki_links = re.findall(r'\[\[(.*?)(?:\|.*?)?\]\]', text_content)
                for link in wiki_links:
                    # Skip if it looks like a URL
                    if link.startswith(('http:', 'https:')):
                        continue
                    # Strip anchors or block references (e.g., #heading, #^blockid)
                    link = link.split('#', 1)[0]
                    # Normalize file extension
                    base, ext = os.path.splitext(link)
                    if ext == '':
                        # If no extension, assume markdown note
                        link = link + '.md'
                    files.append(link)
        
        return files

def extract_md_files(md_path):
    with open(md_path, 'r', encoding='utf-8') as f:
        content = f.read()
        # Wiki links: [[Note]] or [[Note|Alias]]
        wiki_links = re.findall(r'\[\[(.*?)(?:\|.*?)?\]\]', content)
        # Markdown links: [text](path) and images ![alt](path)
        md_and_img_links = re.findall(r'!??\[.*?\]\((.*?)\)', content)

        files = []
        # Normalize wiki links to .md (if no extension provided)
        for link in wiki_links:
            if link.startswith(('http:', 'https:')):
                continue
            # Strip anchors or block references
            link = link.split('#', 1)[0]
            base, ext = os.path.splitext(link)
            if ext == '':
                # If no extension, assume markdown note
                link = link + '.md'
            files.append(link)

        # Include both image and normal links from markdown
        for link in md_and_img_links:
            if link.startswith(('http:', 'https:')):
                continue
            if '|' in link:
                # Ignore malformed paths containing '|'
                continue
            # Remove anchors and query parameters from URL/path
            link = re.split(r'[\#\?]', link)[0]
            files.append(link)

        return files

def find_file_in_vault(vault_path, filename):
    """Search the vault for a file with the given name, return relative path if found."""
    for root, _, files in os.walk(vault_path):
        if filename in files:
            full_path = os.path.join(root, filename)
            rel_path = os.path.relpath(full_path, vault_path)
            return rel_path
    return None

def resolve_dependencies(vault_path, initial_files):
    """Resolve transitive dependencies starting from initial files.

    Returns a tuple: (dependencies_set, missing_references)
    where missing_references is a list of dicts {"ref": <path>, "reason": "not_found_in_vault"} discovered during resolution.
    """
    to_process   = set(initial_files)
    processed    = set()
    dependencies = set(initial_files)
    missing_refs = []

    while to_process:
        current = to_process.pop()
        processed.add(current)
        current_path = os.path.join(vault_path, current)

        print(f"Checking: {current_path}")
        if not os.path.exists(current_path):
            # Search the vault for the file by filename
            filename = os.path.basename(current)
            found_path = find_file_in_vault(vault_path, filename)
            if found_path:
                print(f"File found at: {found_path}")
                current = found_path
                current_path = os.path.join(vault_path, current)
                dependencies.add(current)
            else:
                print(f"Warning: {current} not found in vault (path: {current_path}).")
                missing_refs.append({"ref": current, "reason": "not_found_in_vault"})
                continue

        if current.endswith('.canvas'):
            refs = extract_canvas_files(current_path)
        elif current.endswith('.md'):
            refs = extract_md_files(current_path)
        else:
            # Non-canvas/md referenced files are included for copy but don't have further refs
            continue

        for ref in refs:
            ref = os.path.normpath(ref)
            if ref not in processed:
                dependencies.add(ref)
                to_process.add(ref)

    return dependencies, missing_refs

def copy_files(vault_path, output_path, files_to_copy):
    """Copy files to output_path. Returns (copied, ignored_with_reason).

    ignored_with_reason: list of dicts {"ref": <path>, "reason": "missing"|"permission_denied"}
    """
    ignored = []
    copied = []

    for rel_path in files_to_copy:
        src = os.path.join(vault_path, rel_path)
        dst = os.path.join(output_path, rel_path)

        if os.path.exists(src):
            try:
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                shutil.copy2(src, dst)
                copied.append(rel_path)
            except PermissionError:
                print(f"Warning: Permission denied when copying: {rel_path}")
                ignored.append({"ref": rel_path, "reason": "permission_denied"})
        else:
            print(f"Warning: Missing file: {rel_path}")
            ignored.append({"ref": rel_path, "reason": "missing"})

    if ignored:
        print("\n--- Ignored files ---")
        for i in ignored:
            print(f"- {i['ref']} ({i['reason']})")

    return copied, ignored

def select_subvault(vault_path):
    print(f"\nMain vault: {vault_path}")
    subvault = input("Enter the relative path of the subfolder you want to export (e.g., Projects\\MyProject): ").strip()
    subvault_path = os.path.join(vault_path, subvault)
    if not os.path.exists(subvault_path):
        print(f"Error: The folder {subvault_path} does not exist in the vault.")
        return None
    return subvault, subvault_path

def select_canvas_files(vault_path, subvault, subvault_path):
    canvas_files = []
    for root, _, files in os.walk(subvault_path):
        for file in files:
            if file.endswith('.canvas'):
                rel_path = os.path.relpath(os.path.join(root, file), vault_path)
                canvas_files.append(rel_path)
    
    if not canvas_files:
        print(f"No .canvas files found in subfolder {subvault}.")
        return None
    
    print(f"\nAvailable .canvas files in {subvault}:")
    for i, canvas in enumerate(canvas_files, 1):
        print(f"{i}. {canvas}")
    
    print("\nEnter the numbers of the .canvas files you want to export (separated by space) or 'all' for all.")
    choice = input("Your choice: ").strip().lower()
    
    if choice == 'all':
        return canvas_files
    
    try:
        selected_indices = [int(x) for x in choice.split()]
        if not all(1 <= x <= len(canvas_files) for x in selected_indices):
            print(f"Please choose numbers between 1 and {len(canvas_files)}.")
            return None
        return [canvas_files[i - 1] for i in selected_indices]
    except ValueError:
        print("Invalid input. Use numbers separated by space or 'all'.")
        return None

def main():
    vault_path = r'C:\Users\Stefano\Documents\Obsidian Vault'
    output_path = r'C:\Users\Stefano\Desktop\Export_Output'
    
    # Specific .canvas file to export
    canvas_file = r'Files\Example.canvas'
    canvas_full_path = os.path.join(vault_path, canvas_file)
    
    print(f"Main vault: {vault_path}")
    print(f".canvas file: {canvas_file}")
    print(f"Destination: {output_path}")
    
    # Check if the .canvas file exists
    if not os.path.exists(canvas_full_path):
        print(f"Error: The file {canvas_full_path} was not found.")
        return
    
    # Use only the specified .canvas file
    initial_files = [canvas_file]
    
    print("\nResolving dependencies...")
    deps = resolve_dependencies(vault_path, initial_files)
    
    print(f"\nCopying {len(deps)} files to {output_path}...")
    copy_files(vault_path, output_path, deps)
    print("\nExport completed.")

if __name__ == '__main__':
    main()