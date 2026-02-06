#!/usr/bin/env python3
"""
Complete automation script: Environment check → GUI startup → Auto commit → Push
"""

import os
import sys
import subprocess
import tkinter as tk
from tkinter import messagebox, scrolledtext
import threading
import time
from datetime import datetime

class GitAutomationGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Git Automation Tool")
        self.root.geometry("600x400")
        
        # Status variables
        self.status_var = tk.StringVar(value="Ready")
        self.auto_commit_enabled = tk.BooleanVar(value=True)
        
        self.setup_ui()
        self.check_environment()
        
    def setup_ui(self):
        # Main frame
        main_frame = tk.Frame(self.root, padx=10, pady=10)
        main_frame.grid(row=0, column=0, sticky="wens")
        
        # Status label
        status_label = tk.Label(main_frame, textvariable=self.status_var, font=("Arial", 12))
        status_label.grid(row=0, column=0, columnspan=2, pady=10)
        
        # Auto commit checkbox
        auto_commit_check = tk.Checkbutton(
            main_frame, 
            text="Enable Auto Commit", 
            variable=self.auto_commit_enabled
        )
        auto_commit_check.grid(row=1, column=0, columnspan=2, pady=5)
        
        # Buttons frame
        button_frame = tk.Frame(main_frame)
        button_frame.grid(row=2, column=0, columnspan=2, pady=10)
        
        # Control buttons
        tk.Button(button_frame, text="Check Environment", command=self.check_environment).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="Commit & Push", command=self.commit_and_push).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="Start Auto Mode", command=self.start_auto_mode).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="Stop Auto Mode", command=self.stop_auto_mode).pack(side=tk.LEFT, padx=5)
        
        # Log area
        log_label = tk.Label(main_frame, text="Activity Log:", font=("Arial", 10, "bold"))
        log_label.grid(row=3, column=0, columnspan=2, sticky=tk.W, pady=(10, 5))
        
        self.log_text = scrolledtext.ScrolledText(main_frame, height=15, width=70)
        self.log_text.grid(row=4, column=0, columnspan=2, sticky="wens")
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(4, weight=1)
        
        # Auto mode flag
        self.auto_mode_running = False
        
    def log(self, message):
        """Add timestamped message to log"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_text.insert(tk.END, f"[{timestamp}] {message}\n")
        self.log_text.see(tk.END)
        self.root.update()
        
    def run_command(self, command, description=""):
        """Run shell command and return result"""
        try:
            self.log(f"Running: {command}")
            result = subprocess.run(
                command, 
                shell=True, 
                capture_output=True, 
                text=True, 
                timeout=30
            )
            
            if result.stdout:
                self.log(f"Output: {result.stdout.strip()}")
            if result.stderr:
                self.log(f"Error: {result.stderr.strip()}")
                
            return result.returncode == 0, result.stdout, result.stderr
        except subprocess.TimeoutExpired:
            self.log(f"Command timed out: {command}")
            return False, "", "Command timed out"
        except Exception as e:
            self.log(f"Exception: {str(e)}")
            return False, "", str(e)
            
    def check_environment(self):
        """Check git environment and repository status"""
        self.status_var.set("Checking environment...")
        self.log("=== Environment Check Started ===")
        
        # Check if git is installed
        success, _, _ = self.run_command("git --version", "Git version check")
        if not success:
            self.status_var.set("Git not found!")
            messagebox.showerror("Error", "Git is not installed or not in PATH")
            return
            
        # Check if we're in a git repository
        success, _, _ = self.run_command("git status", "Git status check")
        if not success:
            self.status_var.set("Not a git repository!")
            messagebox.showerror("Error", "Current directory is not a git repository")
            return
            
        # Check remote configuration
        success, stdout, _ = self.run_command("git remote -v", "Remote check")
        if success and stdout:
            self.log("Remote repositories configured:")
            self.log(stdout.strip())
        else:
            self.log("No remote repositories configured")
            
        # Check for changes
        success, stdout, _ = self.run_command("git status --porcelain", "Changes check")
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
        
    def commit_and_push(self):
        """Commit all changes and push to remote"""
        self.status_var.set("Committing & pushing...")
        self.log("=== Commit & Push Started ===")
        
        # Add all changes
        success, _, stderr = self.run_command("git add .", "Add all changes")
        if not success:
            self.status_var.set("Failed to add changes")
            messagebox.showerror("Error", f"Failed to add changes: {stderr}")
            return
            
        # Check if there's anything to commit
        success, stdout, _ = self.run_command("git status --porcelain", "Check staged")
        if not success or not stdout.strip():
            self.log("No changes to commit")
            self.status_var.set("No changes to commit")
            return
            
        # Create commit with timestamp
        commit_message = f"Auto commit: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        success, _, stderr = self.run_command(f'git commit -m "{commit_message}"', "Create commit")
        if not success:
            if "nothing to commit" in stderr:
                self.log("Nothing to commit")
                self.status_var.set("No changes to commit")
                return
            self.status_var.set("Failed to commit")
            messagebox.showerror("Error", f"Failed to commit: {stderr}")
            return
            
        self.log(f"Created commit: {commit_message}")
        
        # Push to remote
        success, _, stderr = self.run_command("git push", "Push to remote")
        if not success:
            self.status_var.set("Failed to push")
            messagebox.showerror("Error", f"Failed to push: {stderr}")
            return
            
        self.status_var.set("Successfully pushed!")
        self.log("=== Commit & Push Complete ===")
        messagebox.showinfo("Success", "Changes committed and pushed successfully!")
        
    def auto_commit_worker(self):
        """Background worker for auto-commit mode"""
        while self.auto_mode_running:
            try:
                # Check for changes
                success, stdout, _ = self.run_command("git status --porcelain", "Auto-check changes")
                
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

def main():
    """Main entry point"""
    try:
        # Create GUI
        root = tk.Tk()
        app = GitAutomationGUI(root)
        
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