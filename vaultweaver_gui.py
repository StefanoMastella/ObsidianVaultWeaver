import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import os
import json
import re
import shutil
import threading
from pathlib import Path

# Importar funções do algoritmo existente
from canvas2others_converter_2 import (
    extract_canvas_files,
    extract_md_files,
    find_file_in_vault,
    resolve_dependencies,
    copy_files
)

class VaultWeaverGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("VaultWeaver")
        self.root.geometry("400x150")
        self.root.resizable(False, False)
        
        # Variables
        self.selected_file = tk.StringVar()
        self.selected_destination = tk.StringVar()
        
        self.setup_ui()
        
    def setup_ui(self):
        # Frame principal
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Field 1: Select file
        ttk.Label(main_frame, text="File:").grid(row=0, column=0, sticky=tk.W, pady=(0, 5))
        
        file_frame = ttk.Frame(main_frame)
        file_frame.grid(row=0, column=1, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 5))
        
        self.file_entry = ttk.Entry(file_frame, textvariable=self.selected_file, width=30)
        self.file_entry.grid(row=0, column=0, sticky=(tk.W, tk.E))
        
        ttk.Button(file_frame, text="...", command=self.select_file, width=3).grid(row=0, column=1, padx=(5, 0))
        
        file_frame.columnconfigure(0, weight=1)
        
        # Field 2: Select destination folder
        ttk.Label(main_frame, text="Destination:").grid(row=1, column=0, sticky=tk.W, pady=(0, 5))
        
        destination_frame = ttk.Frame(main_frame)
        destination_frame.grid(row=1, column=1, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 5))
        
        self.destination_entry = ttk.Entry(destination_frame, textvariable=self.selected_destination, width=30)
        self.destination_entry.grid(row=0, column=0, sticky=(tk.W, tk.E))
        
        ttk.Button(destination_frame, text="...", command=self.select_destination, width=3).grid(row=0, column=1, padx=(5, 0))
        
        destination_frame.columnconfigure(0, weight=1)
        
        # Progress bar
        self.progress = ttk.Progressbar(main_frame, mode='determinate')
        self.progress.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(10, 5))
        
        # Status label
        self.status_label = ttk.Label(main_frame, text="Ready to export")
        self.status_label.grid(row=3, column=0, columnspan=3, pady=(0, 5))
        
        # Export button
        self.export_btn = ttk.Button(main_frame, text="Export", command=self.export)
        self.export_btn.grid(row=4, column=0, columnspan=3, pady=(5, 0))
        
        # Configure grid weights
        main_frame.columnconfigure(1, weight=1)
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        
    def select_file(self):
        """Select .canvas or .md file"""
        file = filedialog.askopenfilename(
            title="Select file",
            filetypes=[
                ("Obsidian files", "*.canvas *.md"),
                ("Canvas files", "*.canvas"),
                ("Markdown files", "*.md"),
                ("All files", "*.*")
            ]
        )
        if file:
            self.selected_file.set(file)
            
    def select_destination(self):
        """Select destination folder"""
        folder = filedialog.askdirectory(title="Select destination folder")
        if folder:
            self.selected_destination.set(folder)
            
    def export(self):
        """Start export process"""
        file = self.selected_file.get().strip()
        destination = self.selected_destination.get().strip()
        
        # Validations
        if not file:
            messagebox.showerror("Error", "Please select a file.")
            return
            
        if not destination:
            messagebox.showerror("Error", "Please select a destination folder.")
            return
            
        if not os.path.exists(file):
            messagebox.showerror("Error", "The selected file does not exist.")
            return
            
        if not os.path.exists(destination):
            messagebox.showerror("Error", "The destination folder does not exist.")
            return
            
        # Disable button during processing
        self.export_btn.config(state='disabled')
        self.progress['value'] = 0
        self.status_label.config(text="Starting export...")
        
        # Execute in separate thread to avoid freezing the interface
        thread = threading.Thread(target=self.process_export, args=(file, destination))
        thread.daemon = True
        thread.start()
        
    def process_export(self, file, destination):
        """Process export in separate thread"""
        try:
            # Determine vault_path (parent folder of the file)
            file_path = Path(file)
            vault_path = str(file_path.parent)
            
            # Find TOP-MOST vault root (look for .obsidian)
            current_path = file_path.parent
            topmost = None
            while current_path.parent != current_path:
                if (current_path / '.obsidian').exists():
                    topmost = str(current_path)
                current_path = current_path.parent
            if topmost:
                vault_path = topmost
            
            # File relative to vault
            relative_file = os.path.relpath(file, vault_path)
            
            # Create destination folder with main file name
            file_name = file_path.stem  # Name without extension
            export_folder = os.path.join(destination, f"{file_name}_vault_exported")
            os.makedirs(export_folder, exist_ok=True)
            
            self.root.after(0, lambda: self.status_label.config(text="Resolving dependencies..."))
            self.root.after(0, lambda: self.progress.config(value=25))
            
            # Resolve dependencies
            deps_result = resolve_dependencies(vault_path, [relative_file])
            # Backward compatibility: handle both tuple and set returns
            if isinstance(deps_result, tuple):
                deps, missing_refs = deps_result
            else:
                deps = deps_result
                missing_refs = []
            
            self.root.after(0, lambda: self.status_label.config(text=f"Copying {len(deps)} files..."))
            self.root.after(0, lambda: self.progress.config(value=50))

            # Copy files to specific folder
            copied, ignored = copy_files(vault_path, export_folder, deps)

            # Generate export report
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
                    rep.write("- Standard Markdown links and images are now included.\n")
                    rep.write("- Files searched by name across the vault when paths are missing.\n")
            except Exception as e:
                # If report generation fails, continue without blocking the export
                print(f"Failed to write export report: {e}")
            
            self.root.after(0, lambda: self.progress.config(value=100))
            self.root.after(0, lambda: self.status_label.config(text="Export completed!"))
            summary_msg = (
                f"Export completed!\n"
                f"Dependencies discovered: {len(deps)}\n"
                f"Copied: {len(copied)} | Ignored: {len(ignored)} | Missing (resolution): {len(missing_refs)}\n\n"
                f"Report saved to: {report_path}"
            )
            self.root.after(0, lambda: messagebox.showinfo("Success", summary_msg))
            
        except Exception as e:
            self.root.after(0, lambda: self.status_label.config(text="Export error"))
            self.root.after(0, lambda: messagebox.showerror("Error", f"Error during export:\n{str(e)}"))
            
        finally:
            # Re-enable button
            self.root.after(0, lambda: self.export_btn.config(state='normal'))
            self.root.after(0, lambda: self.progress.config(value=0))
            self.root.after(0, lambda: self.status_label.config(text="Ready to export"))

def main():
    root = tk.Tk()
    app = VaultWeaverGUI(root)
    root.mainloop()

if __name__ == '__main__':
    main()