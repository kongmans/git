#!/usr/bin/env python3
"""
Enhanced Git Automation Tool with folder selection, git init, and git restore functionality
"""

import os
import sys
import subprocess
import tkinter as tk
from tkinter import ttk, messagebox, filedialog, scrolledtext
import threading
import time
from datetime import datetime
from pathlib import Path
import json

class EnhancedGitAutomationGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Enhanced Git Automation Tool")
        self.root.geometry("1000x800")
        self.root.resizable(True, True)
        
        # Status variables
        self.status_var = tk.StringVar(value="Ready")
        self.auto_commit_enabled = tk.BooleanVar(value=True)
        self.selected_folder = tk.StringVar()
        self.folder_history = []
        
        # Git configuration
        self.git_config = {
            'username': '',
            'email': '',
            'token': '',
            'remote_url': '',
            'remote_name': 'origin'
        }
        
        self.setup_ui()
        self.load_config()
        self.auto_detect_current_folder()
        
    def setup_ui(self):
        # Main container with notebook for tabs
        main_container = ttk.Frame(self.root, padding="10")
        main_container.grid(row=0, column=0, sticky="nsew")
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        
        # Create notebook for tabs
        self.notebook = ttk.Notebook(main_container)
        self.notebook.grid(row=0, column=0, sticky="nsew", pady=(0, 10))
        main_container.columnconfigure(0, weight=1)
        main_container.rowconfigure(0, weight=1)
        
        # Create tabs
        self.create_main_tab()
        self.create_folder_tab()
        self.create_init_tab()
        self.create_restore_tab()
        
        # Status bar at bottom
        self.create_status_bar(main_container)
        
        # Auto mode flag
        self.auto_mode_running = False
        
    def create_main_tab(self):
        """Main automation tab"""
        main_frame = ttk.Frame(self.notebook)
        self.notebook.add(main_frame, text="Main Automation")
        
        # Status section
        status_frame = ttk.LabelFrame(main_frame, text="Status", padding="10")
        status_frame.grid(row=0, column=0, columnspan=2, sticky="ew", pady=5)
        
        status_label = ttk.Label(status_frame, textvariable=self.status_var, font=("Arial", 12))
        status_label.grid(row=0, column=0, sticky=tk.W)
        
        # Auto commit checkbox
        auto_commit_check = ttk.Checkbutton(
            status_frame, 
            text="Enable Auto Commit", 
            variable=self.auto_commit_enabled
        )
        auto_commit_check.grid(row=0, column=1, sticky=tk.E, padx=20)
        
        # Git configuration section
        config_frame = ttk.LabelFrame(main_frame, text="Git Configuration", padding="10")
        config_frame.grid(row=1, column=0, columnspan=2, sticky="ew", pady=5)
        
        ttk.Label(config_frame, text="Username:").grid(row=0, column=0, sticky=tk.W, pady=2)
        self.username_entry = ttk.Entry(config_frame, width=30)
        self.username_entry.grid(row=0, column=1, pady=2, padx=5)
        
        ttk.Label(config_frame, text="Email:").grid(row=0, column=2, sticky=tk.W, pady=2, padx=(20, 0))
        self.email_entry = ttk.Entry(config_frame, width=30)
        self.email_entry.grid(row=0, column=3, pady=2, padx=5)
        
        ttk.Label(config_frame, text="Token:").grid(row=1, column=0, sticky=tk.W, pady=2)
        self.token_entry = ttk.Entry(config_frame, width=30, show="*")
        self.token_entry.grid(row=1, column=1, pady=2, padx=5)
        
        ttk.Label(config_frame, text="Remote URL:").grid(row=1, column=2, sticky=tk.W, pady=2, padx=(20, 0))
        self.remote_entry = ttk.Entry(config_frame, width=30)
        self.remote_entry.grid(row=1, column=3, pady=2, padx=5)
        
        config_frame.columnconfigure(1, weight=1)
        config_frame.columnconfigure(3, weight=1)
        
        # Control buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=2, column=0, columnspan=2, pady=10)
        
        ttk.Button(button_frame, text="Check Environment", command=self.check_environment).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Configure Git", command=self.configure_git).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Commit & Push", command=self.commit_and_push).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Start Auto Mode", command=self.start_auto_mode).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Stop Auto Mode", command=self.stop_auto_mode).pack(side=tk.LEFT, padx=5)
        
        # Log area
        log_frame = ttk.LabelFrame(main_frame, text="Activity Log", padding="10")
        log_frame.grid(row=3, column=0, columnspan=2, sticky="nsew", pady=5)
        log_frame.columnconfigure(0, weight=1)
        log_frame.rowconfigure(0, weight=1)
        
        self.log_text = scrolledtext.ScrolledText(log_frame, height=20, width=100)
        self.log_text.grid(row=0, column=0, sticky="nsew")
        
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(3, weight=1)
        
    def create_folder_tab(self):
        """Folder selection and management tab"""
        folder_frame = ttk.Frame(self.notebook)
        self.notebook.add(folder_frame, text="Folder Management")
        
        # Current folder display
        current_frame = ttk.LabelFrame(folder_frame, text="Current Working Directory", padding="10")
        current_frame.grid(row=0, column=0, columnspan=2, sticky="ew", pady=5)
        
        ttk.Entry(current_frame, textvariable=self.selected_folder, width=70).grid(row=0, column=0, sticky="ew", padx=5)
        ttk.Button(current_frame, text="Browse", command=self.browse_folder).grid(row=0, column=1, padx=5)
        ttk.Button(current_frame, text="Refresh", command=self.refresh_folder).grid(row=0, column=2, padx=5)
        current_frame.columnconfigure(0, weight=1)
        
        # Folder history
        history_frame = ttk.LabelFrame(folder_frame, text="Recent Folders", padding="10")
        history_frame.grid(row=1, column=0, columnspan=2, sticky="ew", pady=5)
        
        self.folder_listbox = tk.Listbox(history_frame, height=8)
        self.folder_listbox.grid(row=0, column=0, sticky="ew", padx=5, pady=5)
        self.folder_listbox.bind('<Double-Button-1>', self.on_folder_double_click)
        
        history_scrollbar = ttk.Scrollbar(history_frame, orient="vertical", command=self.folder_listbox.yview)
        history_scrollbar.grid(row=0, column=1, sticky="ns", pady=5)
        self.folder_listbox.config(yscrollcommand=history_scrollbar.set)
        
        history_frame.columnconfigure(0, weight=1)
        
        # Folder operations
        folder_ops_frame = ttk.Frame(folder_frame)
        folder_ops_frame.grid(row=2, column=0, columnspan=2, pady=10)
        
        ttk.Button(folder_ops_frame, text="Add to History", command=self.add_folder_to_history).pack(side=tk.LEFT, padx=5)
        ttk.Button(folder_ops_frame, text="Clear History", command=self.clear_folder_history).pack(side=tk.LEFT, padx=5)
        ttk.Button(folder_ops_frame, text="Open in Explorer", command=self.open_in_explorer).pack(side=tk.LEFT, padx=5)
        
        # Folder info
        info_frame = ttk.LabelFrame(folder_frame, text="Folder Information", padding="10")
        info_frame.grid(row=3, column=0, columnspan=2, sticky="ew", pady=5)
        
        self.folder_info_text = scrolledtext.ScrolledText(info_frame, height=10, width=100)
        self.folder_info_text.grid(row=0, column=0, sticky="nsew")
        info_frame.columnconfigure(0, weight=1)
        info_frame.rowconfigure(0, weight=1)
        
        folder_frame.columnconfigure(0, weight=1)
        folder_frame.rowconfigure(3, weight=1)
        
    def create_init_tab(self):
        """Git initialization tab"""
        init_frame = ttk.Frame(self.notebook)
        self.notebook.add(init_frame, text="Git Init")
        
        # Repository settings
        repo_settings_frame = ttk.LabelFrame(init_frame, text="Repository Settings", padding="10")
        repo_settings_frame.grid(row=0, column=0, sticky="ew", pady=5)
        
        ttk.Label(repo_settings_frame, text="Repository Name:").grid(row=0, column=0, sticky=tk.W, pady=2)
        self.repo_name_entry = ttk.Entry(repo_settings_frame, width=40)
        self.repo_name_entry.grid(row=0, column=1, pady=2, padx=5)
        
        ttk.Label(repo_settings_frame, text="Default Branch:").grid(row=1, column=0, sticky=tk.W, pady=2)
        self.default_branch_entry = ttk.Entry(repo_settings_frame, width=40)
        self.default_branch_entry.insert(0, "main")
        self.default_branch_entry.grid(row=1, column=1, pady=2, padx=5)
        
        ttk.Label(repo_settings_frame, text="Initialize with:").grid(row=2, column=0, sticky=tk.W, pady=2)
        
        self.init_options_frame = ttk.Frame(repo_settings_frame)
        self.init_options_frame.grid(row=2, column=1, sticky=tk.W, pady=2)
        
        self.readme_var = tk.BooleanVar(value=True)
        self.gitignore_var = tk.BooleanVar(value=True)
        self.license_var = tk.BooleanVar(value=False)
        
        ttk.Checkbutton(self.init_options_frame, text="README.md", variable=self.readme_var).pack(side=tk.LEFT, padx=5)
        ttk.Checkbutton(self.init_options_frame, text=".gitignore", variable=self.gitignore_var).pack(side=tk.LEFT, padx=5)
        ttk.Checkbutton(self.init_options_frame, text="LICENSE", variable=self.license_var).pack(side=tk.LEFT, padx=5)
        
        repo_settings_frame.columnconfigure(1, weight=1)
        
        # Remote repository setup
        remote_frame = ttk.LabelFrame(init_frame, text="Remote Repository", padding="10")
        remote_frame.grid(row=1, column=0, sticky="ew", pady=5)
        
        ttk.Label(remote_frame, text="Remote Name:").grid(row=0, column=0, sticky=tk.W, pady=2)
        self.remote_name_entry = ttk.Entry(remote_frame, width=40)
        self.remote_name_entry.insert(0, "origin")
        self.remote_name_entry.grid(row=0, column=1, pady=2, padx=5)
        
        ttk.Label(remote_frame, text="Remote URL:").grid(row=1, column=0, sticky=tk.W, pady=2)
        self.remote_url_entry = ttk.Entry(remote_frame, width=60)
        self.remote_url_entry.grid(row=1, column=1, columnspan=2, pady=2, padx=5, sticky="ew")
        
        ttk.Button(remote_frame, text="Generate URL", command=self.generate_remote_url).grid(row=1, column=3, padx=5)
        
        remote_frame.columnconfigure(1, weight=1)
        remote_frame.columnconfigure(2, weight=1)
        
        # Initialization buttons
        init_button_frame = ttk.Frame(init_frame)
        init_button_frame.grid(row=2, column=0, pady=10)
        
        ttk.Button(init_button_frame, text="Initialize Repository", command=self.init_repository).pack(side=tk.LEFT, padx=5)
        ttk.Button(init_button_frame, text="Add Remote", command=self.add_remote).pack(side=tk.LEFT, padx=5)
        ttk.Button(init_button_frame, text="Clone Repository", command=self.clone_repository).pack(side=tk.LEFT, padx=5)
        
        # Init log
        init_log_frame = ttk.LabelFrame(init_frame, text="Initialization Log", padding="10")
        init_log_frame.grid(row=3, column=0, sticky="nsew", pady=5)
        
        self.init_log_text = scrolledtext.ScrolledText(init_log_frame, height=15, width=100)
        self.init_log_text.grid(row=0, column=0, sticky="nsew")
        init_log_frame.columnconfigure(0, weight=1)
        init_log_frame.rowconfigure(0, weight=1)
        
        init_frame.columnconfigure(0, weight=1)
        init_frame.rowconfigure(3, weight=1)
        
    def create_restore_tab(self):
        """Git restore functionality tab"""
        restore_frame = ttk.Frame(self.notebook)
        self.notebook.add(restore_frame, text="Git Restore")
        
        # File status section
        status_frame = ttk.LabelFrame(restore_frame, text="File Status", padding="10")
        status_frame.grid(row=0, column=0, sticky="ew", pady=5)
        
        ttk.Button(status_frame, text="Refresh Status", command=self.refresh_file_status).pack(side=tk.LEFT, padx=5)
        ttk.Button(status_frame, text="Show All Files", command=self.show_all_files).pack(side=tk.LEFT, padx=5)
        ttk.Button(status_frame, text="Show Changed Only", command=self.show_changed_files).pack(side=tk.LEFT, padx=5)
        
        # File list
        file_list_frame = ttk.LabelFrame(restore_frame, text="Files", padding="10")
        file_list_frame.grid(row=1, column=0, sticky="nsew", pady=5)
        
        # Create treeview for file status
        columns = ('Status', 'File')
        self.file_tree = ttk.Treeview(file_list_frame, columns=columns, show='tree headings', height=15)
        self.file_tree.heading('#0', text='Type')
        self.file_tree.heading('Status', text='Status')
        self.file_tree.heading('File', text='File Path')
        
        self.file_tree.column('#0', width=100)
        self.file_tree.column('Status', width=100)
        self.file_tree.column('File', width=400)
        
        self.file_tree.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        
        file_scrollbar = ttk.Scrollbar(file_list_frame, orient="vertical", command=self.file_tree.yview)
        file_scrollbar.grid(row=0, column=1, sticky="ns", pady=5)
        self.file_tree.config(yscrollcommand=file_scrollbar.set)
        
        file_list_frame.columnconfigure(0, weight=1)
        file_list_frame.rowconfigure(0, weight=1)
        
        # Restore operations
        restore_ops_frame = ttk.LabelFrame(restore_frame, text="Restore Operations", padding="10")
        restore_ops_frame.grid(row=2, column=0, sticky="ew", pady=5)
        
        ttk.Button(restore_ops_frame, text="Restore Selected", command=self.restore_selected).pack(side=tk.LEFT, padx=5)
        ttk.Button(restore_ops_frame, text="Restore All", command=self.restore_all).pack(side=tk.LEFT, padx=5)
        ttk.Button(restore_ops_frame, text="Discard Changes", command=self.discard_changes).pack(side=tk.LEFT, padx=5)
        ttk.Button(restore_ops_frame, text="Unstage All", command=self.unstage_all).pack(side=tk.LEFT, padx=5)
        
        # Restore options
        options_frame = ttk.Frame(restore_ops_frame)
        options_frame.pack(side=tk.RIGHT, padx=20)
        
        self.restore_source_var = tk.StringVar(value="HEAD")
        ttk.Label(options_frame, text="Restore from:").pack(side=tk.LEFT, padx=5)
        ttk.Combobox(options_frame, textvariable=self.restore_source_var, 
                    values=["HEAD", "HEAD~1", "HEAD~2", "WORKTREE"], 
                    width=15, state="readonly").pack(side=tk.LEFT, padx=5)
        
        # Restore log
        restore_log_frame = ttk.LabelFrame(restore_frame, text="Restore Log", padding="10")
        restore_log_frame.grid(row=3, column=0, sticky="nsew", pady=5)
        
        self.restore_log_text = scrolledtext.ScrolledText(restore_log_frame, height=10, width=100)
        self.restore_log_text.grid(row=0, column=0, sticky="nsew")
        restore_log_frame.columnconfigure(0, weight=1)
        restore_log_frame.rowconfigure(0, weight=1)
        
        restore_frame.columnconfigure(0, weight=1)
        restore_frame.rowconfigure(1, weight=1)
        restore_frame.rowconfigure(3, weight=1)
        
    def create_status_bar(self, parent):
        """Create status bar"""
        status_frame = ttk.Frame(parent)
        status_frame.grid(row=1, column=0, sticky="ew", pady=(10, 0))
        
        self.status_label = ttk.Label(status_frame, textvariable=self.status_var, relief=tk.SUNKEN)
        self.status_label.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        parent.columnconfigure(0, weight=1)
        
    def log(self, message, log_type="main"):
        """Add timestamped message to appropriate log"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        formatted_message = f"[{timestamp}] {message}\n"
        
        if log_type == "main":
            self.log_text.insert(tk.END, formatted_message)
            self.log_text.see(tk.END)
        elif log_type == "init":
            self.init_log_text.insert(tk.END, formatted_message)
            self.init_log_text.see(tk.END)
        elif log_type == "restore":
            self.restore_log_text.insert(tk.END, formatted_message)
            self.restore_log_text.see(tk.END)
        elif log_type == "folder":
            self.folder_info_text.insert(tk.END, formatted_message)
            self.folder_info_text.see(tk.END)
            
        self.root.update()
        
    def run_command(self, command, description="", work_dir=None, log_type="main"):
        """Run shell command and return result"""
        try:
            self.log(f"Running: {command}", log_type)
            
            # Use work_dir if provided, otherwise use selected folder
            exec_dir = work_dir if work_dir else self.selected_folder.get()
            
            result = subprocess.run(
                command, 
                shell=True, 
                cwd=exec_dir if exec_dir and os.path.exists(exec_dir) else None,
                capture_output=True, 
                text=True, 
                timeout=60,  # Increased timeout for slower operations
                encoding='utf-8',
                errors='ignore'  # Handle encoding errors gracefully
            )
            
            if result.stdout:
                self.log(f"Output: {result.stdout.strip()}", log_type)
            if result.stderr and result.returncode != 0:
                self.log(f"Error: {result.stderr.strip()}", log_type)
                
            return result.returncode == 0, result.stdout, result.stderr
        except subprocess.TimeoutExpired:
            self.log(f"Command timed out: {command}", log_type)
            return False, "", "Command timed out"
        except Exception as e:
            self.log(f"Exception: {str(e)}", log_type)
            return False, "", str(e)
            
    def auto_detect_current_folder(self):
        """Auto-detect and set current folder"""
        try:
            current_dir = os.getcwd()
            self.selected_folder.set(current_dir)
            self.update_folder_info()
            self.log(f"Current directory: {current_dir}", "folder")
        except Exception as e:
            self.log(f"Failed to detect current folder: {str(e)}", "folder")
        
    def browse_folder(self):
        """Browse for folder"""
        folder = filedialog.askdirectory(initialdir=self.selected_folder.get())
        if folder:
            self.selected_folder.set(folder)
            self.update_folder_info()
            self.log(f"Selected folder: {folder}", "folder")
            
    def refresh_folder(self):
        """Refresh current folder information"""
        self.update_folder_info()
        self.log("Folder information refreshed", "folder")
        
    def update_folder_info(self):
        """Update folder information display"""
        folder = self.selected_folder.get()
        if not folder or not os.path.exists(folder):
            self.folder_info_text.delete(1.0, tk.END)
            self.folder_info_text.insert(tk.END, "Invalid folder path")
            return
            
        info = []
        info.append(f"Path: {folder}")
        info.append(f"Exists: {os.path.exists(folder)}")
        
        if os.path.exists(folder):
            info.append(f"Type: {'Directory' if os.path.isdir(folder) else 'File'}")
            
            if os.path.isdir(folder):
                try:
                    files = os.listdir(folder)
                    info.append(f"Items: {len(files)}")
                    
                    # Check if it's a git repository
                    git_dir = os.path.join(folder, '.git')
                    info.append(f"Git Repository: {'Yes' if os.path.exists(git_dir) else 'No'}")
                    
                    if os.path.exists(git_dir):
                        # Get git status
                        success, stdout, _ = self.run_command("git status --porcelain", "", folder, "folder")
                        if success and stdout:
                            changes = stdout.strip().split('\n')
                            info.append(f"Changed Files: {len([c for c in changes if c.strip()])}")
                            
                except Exception as e:
                    info.append(f"Error reading folder: {str(e)}")
                    
        self.folder_info_text.delete(1.0, tk.END)
        self.folder_info_text.insert(tk.END, '\n'.join(info))
        
    def add_folder_to_history(self):
        """Add current folder to history"""
        folder = self.selected_folder.get()
        if folder and folder not in self.folder_history:
            self.folder_history.append(folder)
            self.update_folder_listbox()
            self.log(f"Added to history: {folder}", "folder")
            
    def update_folder_listbox(self):
        """Update folder history listbox"""
        self.folder_listbox.delete(0, tk.END)
        for folder in self.folder_history:
            self.folder_listbox.insert(tk.END, folder)
            
    def clear_folder_history(self):
        """Clear folder history"""
        self.folder_history = []
        self.update_folder_listbox()
        self.log("Folder history cleared", "folder")
        
    def on_folder_double_click(self, event):
        """Handle folder double-click"""
        selection = self.folder_listbox.curselection()
        if selection:
            folder = self.folder_listbox.get(selection[0])
            self.selected_folder.set(folder)
            self.update_folder_info()
            self.log(f"Switched to: {folder}", "folder")
            
    def open_in_explorer(self):
        """Open folder in file explorer"""
        folder = self.selected_folder.get()
        if folder and os.path.exists(folder):
            if sys.platform == "win32":
                os.startfile(folder)
            elif sys.platform == "darwin":
                subprocess.run(["open", folder])
            else:
                subprocess.run(["xdg-open", folder])
            self.log(f"Opened in explorer: {folder}", "folder")
        else:
            messagebox.showerror("Error", "Invalid folder path")
            
    def check_environment(self):
        """Check git environment and repository status"""
        self.status_var.set("Checking environment...")
        self.log("=== Environment Check Started ===")
        
        work_dir = self.selected_folder.get()
        
        # Check if git is installed
        success, _, _ = self.run_command("git --version", "Git version check")
        if not success:
            self.status_var.set("Git not found!")
            messagebox.showerror("Error", "Git is not installed or not in PATH")
            return
            
        # Check if we're in a git repository
        success, _, _ = self.run_command("git status", "Git status check", work_dir)
        if not success:
            self.status_var.set("Not a git repository!")
            messagebox.showerror("Error", "Selected directory is not a git repository")
            return
            
        # Check remote configuration
        success, stdout, _ = self.run_command("git remote -v", "Remote check", work_dir)
        if success and stdout:
            self.log("Remote repositories configured:")
            self.log(stdout.strip())
        else:
            self.log("No remote repositories configured")
            
        # Check for changes
        success, stdout, _ = self.run_command("git status --porcelain", "Changes check", work_dir)
        if success:
            if stdout.strip():
                changes = stdout.strip().split('\n')
                self.log(f"Found {len(changes)} changed file(s):")
                for change in changes:
                    self.log(f"  {change}")
            else:
                self.log("No changes detected")
                
        self.status_var.set("Environment OK")
        self.log("=== Environment Check Complete ===")
        
    def configure_git(self):
        """Configure git user settings"""
        username = self.username_entry.get().strip()
        email = self.email_entry.get().strip()
        work_dir = self.selected_folder.get()
        
        if not username or not email:
            messagebox.showerror("Error", "Please enter username and email")
            return
            
        self.log("=== Configuring Git ===")
        
        # Set username
        success, _, _ = self.run_command(f'git config user.name "{username}"', "Set username", work_dir)
        if not success:
            self.log("Failed to set username")
            return
            
        # Set email
        success, _, _ = self.run_command(f'git config user.email "{email}"', "Set email", work_dir)
        if not success:
            self.log("Failed to set email")
            return
            
        self.log("Git configuration completed successfully")
        self.save_config()
        messagebox.showinfo("Success", "Git configuration updated successfully!")
        
    def commit_and_push(self):
        """Commit all changes and push to remote"""
        self.status_var.set("Committing & pushing...")
        self.log("=== Commit & Push Started ===")
        
        work_dir = self.selected_folder.get()
        
        if not work_dir or not os.path.exists(work_dir):
            messagebox.showerror("Error", "Please select a valid folder")
            self.status_var.set("Invalid folder")
            return
        
        # Add all changes
        success, _, stderr = self.run_command("git add .", "Add all changes", work_dir)
        if not success:
            self.status_var.set("Failed to add changes")
            messagebox.showerror("Error", f"Failed to add changes: {stderr}")
            return
            
        # Check if there's anything to commit
        success, stdout, _ = self.run_command("git status --porcelain", "Check staged", work_dir)
        if not success or not stdout.strip():
            self.log("No changes to commit")
            self.status_var.set("No changes to commit")
            messagebox.showinfo("Info", "No changes to commit")
            return
            
        # Create commit with timestamp
        commit_message = f"Auto commit: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        success, _, stderr = self.run_command(f'git commit -m "{commit_message}"', "Create commit", work_dir)
        if not success:
            if "nothing to commit" in stderr.lower():
                self.log("Nothing to commit")
                self.status_var.set("No changes to commit")
                messagebox.showinfo("Info", "No changes to commit")
                return
            self.status_var.set("Failed to commit")
            messagebox.showerror("Error", f"Failed to commit: {stderr}")
            return
            
        self.log(f"Created commit: {commit_message}")
        
        # Check if remote exists before pushing
        success, stdout, _ = self.run_command("git remote", "Check remotes", work_dir)
        if not success or not stdout.strip():
            self.status_var.set("Commit created (no remote)")
            messagebox.showwarning("Warning", "No remote repository configured. Commit created but not pushed.")
            self.log("=== Commit Complete (No Remote) ===")
            return
            
        # Try to push to remote (handle different remote names)
        remote_name = "origin"  # Default remote name
        if stdout.strip():
            # Get first remote name from output
            remotes = stdout.strip().split('\n')
            remote_name = remotes[0].strip()
        
        # Get current branch
        success, branch_output, _ = self.run_command("git branch --show-current", "Get current branch", work_dir)
        current_branch = branch_output.strip() if success and branch_output else "main"
            
        success, _, stderr = self.run_command(f"git push {remote_name} {current_branch}", f"Push to {remote_name}", work_dir)
        if not success:
            self.status_var.set("Failed to push")
            messagebox.showerror("Error", f"Failed to push to {remote_name}: {stderr}")
            return
            
        self.status_var.set("Successfully pushed!")
        self.log("=== Commit & Push Complete ===")
        messagebox.showinfo("Success", "Changes committed and pushed successfully!")
        
    def auto_commit_worker(self):
        """Background worker for auto-commit mode"""
        while self.auto_mode_running:
            try:
                work_dir = self.selected_folder.get()
                
                # Check for changes
                success, stdout, _ = self.run_command("git status --porcelain", "Auto-check changes", work_dir)
                
                if success and stdout.strip() and self.auto_commit_enabled.get():
                    self.log("Auto-commit: Changes detected, committing...")
                    self.commit_and_push()
                else:
                    self.log("Auto-commit: No changes detected")
                    
            except Exception as e:
                self.log(f"Auto-commit error: {str(e)}")
                
            # Wait 30 seconds before next check
            for _ in range(30):
                if not self.auto_mode_running:
                    break
                time.sleep(1)
                
    def start_auto_mode(self):
        """Start automatic commit mode"""
        if self.auto_mode_running:
            self.log("Auto mode already running")
            return
            
        self.auto_mode_running = True
        self.status_var.set("Auto mode running")
        self.log("=== Auto Mode Started ===")
        
        # Start background thread
        self.auto_thread = threading.Thread(target=self.auto_commit_worker, daemon=True)
        self.auto_thread.start()
        
        messagebox.showinfo("Auto Mode", "Automatic commit mode started!")
        
    def stop_auto_mode(self):
        """Stop automatic commit mode"""
        self.auto_mode_running = False
        self.status_var.set("Auto mode stopped")
        self.log("=== Auto Mode Stopped ===")
        messagebox.showinfo("Auto Mode", "Automatic commit mode stopped!")
        
    def init_repository(self):
        """Initialize git repository"""
        work_dir = self.selected_folder.get()
        repo_name = self.repo_name_entry.get().strip()
        default_branch = self.default_branch_entry.get().strip()
        
        if not work_dir or not os.path.exists(work_dir):
            messagebox.showerror("Error", "Please select a valid folder")
            return
            
        self.log("=== Initializing Repository ===", "init")
        
        # Initialize git repository
        success, _, _ = self.run_command("git init", "Initialize repository", work_dir, "init")
        if not success:
            self.log("Failed to initialize repository", "init")
            return
            
        # Set default branch name
        if default_branch:
            success, _, _ = self.run_command(f"git branch -M {default_branch}", "Set default branch", work_dir, "init")
            if success:
                self.log(f"Default branch set to: {default_branch}", "init")
                
        # Create README.md if requested
        if self.readme_var.get():
            readme_content = f"# {repo_name or 'Repository'}\n\n"
            readme_content += f"Created on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
            
            readme_path = os.path.join(work_dir, "README.md")
            try:
                with open(readme_path, 'w', encoding='utf-8') as f:
                    f.write(readme_content)
                self.log("Created README.md", "init")
            except Exception as e:
                self.log(f"Failed to create README.md: {str(e)}", "init")
                
        # Create .gitignore if requested
        if self.gitignore_var.get():
            gitignore_content = """# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg

# Virtual environments
venv/
env/
ENV/

# IDE
.vscode/
.idea/
*.swp
*.swo

# OS
.DS_Store
Thumbs.db
"""
            
            gitignore_path = os.path.join(work_dir, ".gitignore")
            try:
                with open(gitignore_path, 'w', encoding='utf-8') as f:
                    f.write(gitignore_content)
                self.log("Created .gitignore", "init")
            except Exception as e:
                self.log(f"Failed to create .gitignore: {str(e)}", "init")
                
        # Create LICENSE if requested
        if self.license_var.get():
            license_content = """MIT License

Copyright (c) """ + str(datetime.now().year) + """

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""
            
            license_path = os.path.join(work_dir, "LICENSE")
            try:
                with open(license_path, 'w', encoding='utf-8') as f:
                    f.write(license_content)
                self.log("Created LICENSE", "init")
            except Exception as e:
                self.log(f"Failed to create LICENSE: {str(e)}", "init")
                
        # Initial commit
        success, _, _ = self.run_command("git add .", "Add files", work_dir, "init")
        if success:
            success, _, _ = self.run_command('git commit -m "Initial commit"', "Initial commit", work_dir, "init")
            if success:
                self.log("Initial commit created", "init")
                
        self.log("=== Repository Initialization Complete ===", "init")
        messagebox.showinfo("Success", "Repository initialized successfully!")
        
    def add_remote(self):
        """Add remote repository"""
        work_dir = self.selected_folder.get()
        remote_name = self.remote_name_entry.get().strip()
        remote_url = self.remote_url_entry.get().strip()
        
        if not remote_name or not remote_url:
            messagebox.showerror("Error", "Please enter remote name and URL")
            return
            
        self.log(f"=== Adding Remote: {remote_name} ===", "init")
        
        success, _, _ = self.run_command(f"git remote add {remote_name} {remote_url}", "Add remote", work_dir, "init")
        if success:
            self.log(f"Remote '{remote_name}' added successfully", "init")
            messagebox.showinfo("Success", f"Remote '{remote_name}' added successfully!")
        else:
            self.log(f"Failed to add remote '{remote_name}'", "init")
            messagebox.showerror("Error", f"Failed to add remote '{remote_name}'")
            
    def clone_repository(self):
        """Clone repository"""
        work_dir = self.selected_folder.get()
        remote_url = self.remote_url_entry.get().strip()
        
        if not remote_url:
            messagebox.showerror("Error", "Please enter repository URL to clone")
            return
            
        self.log(f"=== Cloning Repository ===", "init")
        
        success, _, _ = self.run_command(f"git clone {remote_url}", "Clone repository", work_dir, "init")
        if success:
            self.log("Repository cloned successfully", "init")
            messagebox.showinfo("Success", "Repository cloned successfully!")
        else:
            self.log("Failed to clone repository", "init")
            messagebox.showerror("Error", "Failed to clone repository")
            
    def generate_remote_url(self):
        """Generate remote URL based on platform and user info"""
        username = self.username_entry.get().strip()
        repo_name = self.repo_name_entry.get().strip()
        
        if not username or not repo_name:
            messagebox.showerror("Error", "Please enter username and repository name")
            return
            
        # Simple GitHub URL generation
        url = f"https://github.com/{username}/{repo_name}.git"
        self.remote_url_entry.delete(0, tk.END)
        self.remote_url_entry.insert(0, url)
        self.log(f"Generated URL: {url}", "init")
        
    def refresh_file_status(self):
        """Refresh file status in restore tab"""
        work_dir = self.selected_folder.get()
        
        # Clear existing items
        for item in self.file_tree.get_children():
            self.file_tree.delete(item)
            
        # Get git status
        success, stdout, _ = self.run_command("git status --porcelain", "Get file status", work_dir, "restore")
        
        if success and stdout:
            lines = stdout.strip().split('\n')
            for line in lines:
                if line.strip():
                    status = line[:2]
                    file_path = line[3:]
                    
                    # Determine file type and status
                    if status == '??':
                        node_type = "Untracked"
                        status_text = "Untracked"
                    elif status == ' M':
                        node_type = "Modified"
                        status_text = "Modified"
                    elif status == 'A ':
                        node_type = "Added"
                        status_text = "Staged"
                    elif status == 'M ':
                        node_type = "Modified"
                        status_text = "Staged"
                    elif status == 'D ':
                        node_type = "Deleted"
                        status_text = "Staged"
                    elif status == ' D':
                        node_type = "Deleted"
                        status_text = "Modified"
                    else:
                        node_type = "Changed"
                        status_text = status
                        
                    self.file_tree.insert('', 'end', text=node_type, values=(status_text, file_path))
                    
        self.log("File status refreshed", "restore")
        
    def restore_selected(self):
        """Restore selected files"""
        selection = self.file_tree.selection()
        if not selection:
            messagebox.showerror("Error", "Please select files to restore")
            return
            
        work_dir = self.selected_folder.get()
        restore_source = self.restore_source_var.get()
        
        self.log("=== Restoring Selected Files ===", "restore")
        
        for item in selection:
            values = self.file_tree.item(item, 'values')
            file_path = values[1] if values else ""
            
            if file_path:
                if restore_source == "WORKTREE":
                    command = f"git restore --worktree {file_path}"
                else:
                    command = f"git restore {restore_source} -- {file_path}"
                    
                success, _, _ = self.run_command(command, f"Restore {file_path}", work_dir, "restore")
                if success:
                    self.log(f"Restored: {file_path}", "restore")
                else:
                    self.log(f"Failed to restore: {file_path}", "restore")
                    
        self.refresh_file_status()
        self.log("=== Restore Complete ===", "restore")
        
    def restore_all(self):
        """Restore all files"""
        work_dir = self.selected_folder.get()
        restore_source = self.restore_source_var.get()
        
        result = messagebox.askyesno("Confirm", "Restore all files? This will discard all changes.")
        if not result:
            return
            
        self.log("=== Restoring All Files ===", "restore")
        
        if restore_source == "WORKTREE":
            command = "git restore --worktree ."
        else:
            command = f"git restore {restore_source} -- ."
            
        success, _, _ = self.run_command(command, "Restore all", work_dir, "restore")
        if success:
            self.log("All files restored successfully", "restore")
            self.refresh_file_status()
        else:
            self.log("Failed to restore all files", "restore")
            
        self.log("=== Restore Complete ===", "restore")
        
    def discard_changes(self):
        """Discard all changes"""
        work_dir = self.selected_folder.get()
        
        result = messagebox.askyesno("Confirm", "Discard all changes? This cannot be undone.")
        if not result:
            return
            
        self.log("=== Discarding All Changes ===", "restore")
        
        # Reset all changes
        success, _, _ = self.run_command("git reset --hard HEAD", "Reset to HEAD", work_dir, "restore")
        if success:
            self.log("All changes discarded", "restore")
            self.refresh_file_status()
        else:
            self.log("Failed to discard changes", "restore")
            
        self.log("=== Discard Complete ===", "restore")
        
    def unstage_all(self):
        """Unstage all changes"""
        work_dir = self.selected_folder.get()
        
        self.log("=== Unstaging All Changes ===", "restore")
        
        success, _, _ = self.run_command("git reset", "Unstage all", work_dir, "restore")
        if success:
            self.log("All changes unstaged", "restore")
            self.refresh_file_status()
        else:
            self.log("Failed to unstage changes", "restore")
            
        self.log("=== Unstage Complete ===", "restore")
        
    def show_all_files(self):
        """Show all files including untracked"""
        self.refresh_file_status()
        
    def show_changed_files(self):
        """Show only changed/tracked files"""
        work_dir = self.selected_folder.get()
        
        # Clear existing items
        for item in self.file_tree.get_children():
            self.file_tree.delete(item)
            
        # Get git status (excluding untracked files)
        success, stdout, _ = self.run_command("git status --porcelain -uno", "Get tracked file status", work_dir, "restore")
        
        if success and stdout:
            lines = stdout.strip().split('\n')
            for line in lines:
                if line.strip():
                    status = line[:2]
                    file_path = line[3:]
                    
                    # Determine file type and status
                    if status == ' M':
                        node_type = "Modified"
                        status_text = "Modified"
                    elif status == 'M ':
                        node_type = "Modified"
                        status_text = "Staged"
                    elif status == 'D ':
                        node_type = "Deleted"
                        status_text = "Staged"
                    elif status == ' D':
                        node_type = "Deleted"
                        status_text = "Modified"
                    else:
                        node_type = "Changed"
                        status_text = status
                        
                    self.file_tree.insert('', 'end', text=node_type, values=(status_text, file_path))
                    
        self.log("Showing tracked files only", "restore")
        
    def save_config(self):
        """Save configuration to file"""
        config = {
            'username': self.username_entry.get(),
            'email': self.email_entry.get(),
            'token': self.token_entry.get(),
            'remote_url': self.remote_entry.get(),
            'remote_name': 'origin',
            'last_folder': self.selected_folder.get(),
            'folder_history': self.folder_history,
            'auto_commit': self.auto_commit_enabled.get()
        }
        
        try:
            with open('enhanced_git_config.json', 'w', encoding='utf-8') as f:
                json.dump(config, f, ensure_ascii=False, indent=2)
            self.log("Configuration saved")
        except Exception as e:
            self.log(f"Failed to save configuration: {str(e)}")
            
    def load_config(self):
        """Load configuration from file"""
        try:
            if os.path.exists('enhanced_git_config.json'):
                with open('enhanced_git_config.json', 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    
                self.username_entry.insert(0, config.get('username', ''))
                self.email_entry.insert(0, config.get('email', ''))
                self.token_entry.insert(0, config.get('token', ''))
                self.remote_entry.insert(0, config.get('remote_url', ''))
                self.selected_folder.set(config.get('last_folder', ''))
                self.folder_history = config.get('folder_history', [])
                self.auto_commit_enabled.set(config.get('auto_commit', True))
                
                self.update_folder_listbox()
                self.log("Configuration loaded")
        except Exception as e:
            self.log(f"Failed to load configuration: {str(e)}")

def main():
    """Main entry point"""
    try:
        # Create GUI
        root = tk.Tk()
        app = EnhancedGitAutomationGUI(root)
        
        # Bind close event to save config
        def on_closing():
            app.save_config()
            root.destroy()
            
        root.protocol("WM_DELETE_WINDOW", on_closing)
        
        # Start GUI event loop
        root.mainloop()
        
    except KeyboardInterrupt:
        print("\nScript interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"Fatal error: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()