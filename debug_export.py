import os
import sys
from pathlib import Path

from canvas2others_converter_2 import resolve_dependencies, copy_files

def find_vault_root_from_file(file_path: Path) -> str:
    """Find the TOP-MOST ancestor containing .obsidian as vault root."""
    current_path = file_path.parent
    topmost = None
    while current_path.parent != current_path:
        if (current_path / '.obsidian').exists():
            topmost = str(current_path)
        current_path = current_path.parent
    # If multiple .obsidian folders exist, prefer the highest-level one
    return topmost or str(file_path.parent)

def main():
    if len(sys.argv) < 3:
        print("Usage: python debug_export.py <canvas_or_md_path> <destination_folder>")
        sys.exit(1)

    file = sys.argv[1]
    destination = sys.argv[2]

    file_path = Path(file)
    if not file_path.exists():
        print(f"Error: Selected file does not exist: {file}")
        sys.exit(2)

    if not os.path.exists(destination):
        print(f"Error: Destination folder does not exist: {destination}")
        sys.exit(3)

    # Detect vault root
    vault_path = find_vault_root_from_file(file_path)
    relative_file = os.path.relpath(file, vault_path)

    # Create destination folder with main file name
    file_name = file_path.stem
    export_folder = os.path.join(destination, f"{file_name}_vault_exported")
    os.makedirs(export_folder, exist_ok=True)

    print("Resolving dependencies...")
    deps_result = resolve_dependencies(vault_path, [relative_file])
    if isinstance(deps_result, tuple):
        deps, missing_refs = deps_result
    else:
        deps = deps_result
        missing_refs = []

    print(f"Copying {len(deps)} files...")
    copied, ignored = copy_files(vault_path, export_folder, deps)

    # Write export report
    report_path = os.path.join(export_folder, "export_report.txt")
    try:
        with open(report_path, 'w', encoding='utf-8') as rep:
            rep.write("VaultWeaver - Export Report\n")
            rep.write("===========================\n\n")
            rep.write(f"Vault root: {vault_path}\n")
            rep.write(f"Selected file: {file}\n")
            rep.write(f"Destination: {export_folder}\n\n")
            rep.write(f"Discovered dependencies: {len(deps)}\n")
            for d in sorted(deps):
                rep.write(f"- {d}\n")
            rep.write("\n")
            if missing_refs:
                rep.write(f"Missing during resolution: {len(missing_refs)}\n")
                for m in missing_refs:
                    rep.write(f"- {m['ref']} ({m['reason']})\n")
                rep.write("\n")
            rep.write(f"Copied files: {len(copied)}\n")
            for c in copied:
                rep.write(f"- {c}\n")
            rep.write("\n")
            if ignored:
                rep.write(f"Ignored files: {len(ignored)}\n")
                for i in ignored:
                    rep.write(f"- {i['ref']} ({i['reason']})\n")
                rep.write("\n")
            rep.write("Notes:\n")
            rep.write("- Web URLs (http/https) are not processed.\n")
            rep.write("- Standard Markdown links and images are included.\n")
            rep.write("- Files searched by name across the vault when paths are missing.\n")
    except Exception as e:
        print(f"Failed to write export report: {e}")

    print("\nSummary:")
    print(f"Dependencies discovered: {len(deps)}")
    print(f"Copied: {len(copied)} | Ignored: {len(ignored)} | Missing (resolution): {len(missing_refs)}")
    print(f"Report: {report_path}")

if __name__ == '__main__':
    main()