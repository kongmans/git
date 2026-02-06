import tkinter as tk
from tkinter import ttk, messagebox, filedialog, scrolledtext
import subprocess
import os
import threading
from pathlib import Path

class GitUploaderGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("GitHub/Gitee 代码提交工具")
        self.root.geometry("900x750")
        self.root.resizable(True, True)
        
        # 变量
        self.platform_var = tk.StringVar(value="GitHub")
        self.auth_method_var = tk.StringVar(value="Token")  # Token/SSH
        self.username_var = tk.StringVar()
        self.repo_name_var = tk.StringVar(value="worker-checkin-app")
        self.token_var = tk.StringVar()
        self.commit_msg_var = tk.StringVar(value="Update project files")
        self.branch_var = tk.StringVar(value="main")
        self.local_path_var = tk.StringVar()
        self.remote_var = tk.StringVar()
        self.remotes_list = []
        
        # 用户名和令牌映射
        self.user_tokens = {}  # {username: token}
        
        self.setup_ui()
        
    def setup_ui(self):
        # 主框架
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        
        # 标题
        title_label = ttk.Label(main_frame, text="GitHub/Gitee 代码提交工具", 
                                font=('Arial', 16, 'bold'))
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))
        
        # 平台选择
        platform_frame = ttk.LabelFrame(main_frame, text="平台选择", padding="10")
        platform_frame.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        
        github_radio = ttk.Radiobutton(platform_frame, text="GitHub", variable=self.platform_var, 
                       value="GitHub", command=self.save_config)
        github_radio.grid(row=0, column=0, padx=5)
        gitee_radio = ttk.Radiobutton(platform_frame, text="Gitee", variable=self.platform_var, 
                       value="Gitee", command=self.save_config)
        gitee_radio.grid(row=0, column=1, padx=5)
        
        # 认证方式选择
        auth_frame = ttk.LabelFrame(main_frame, text="认证方式", padding="10")
        auth_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        
        token_radio = ttk.Radiobutton(auth_frame, text="访问令牌 (HTTPS)", variable=self.auth_method_var, 
                      value="Token", command=self.on_auth_method_change)
        token_radio.grid(row=0, column=0, padx=5)
        ssh_radio = ttk.Radiobutton(auth_frame, text="SSH密钥 (免密)", variable=self.auth_method_var, 
                    value="SSH", command=self.on_auth_method_change)
        ssh_radio.grid(row=0, column=1, padx=5)
        
        ttk.Label(auth_frame, text="SSH方式需要配置SSH密钥", foreground="gray").grid(row=0, column=2, padx=20)
        
        # 仓库配置
        repo_frame = ttk.LabelFrame(main_frame, text="仓库配置", padding="10")
        repo_frame.grid(row=3, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        
        ttk.Label(repo_frame, text="用户名:").grid(row=0, column=0, sticky=tk.W, pady=2)
        ttk.Entry(repo_frame, textvariable=self.username_var, width=30).grid(row=0, column=1, pady=2)
        
        ttk.Label(repo_frame, text="仓库名:").grid(row=1, column=0, sticky=tk.W, pady=2)
        ttk.Entry(repo_frame, textvariable=self.repo_name_var, width=30).grid(row=1, column=1, pady=2)
        
        ttk.Label(repo_frame, text="分支:").grid(row=2, column=0, sticky=tk.W, pady=2)
        ttk.Entry(repo_frame, textvariable=self.branch_var, width=30).grid(row=2, column=1, pady=2)
        
        ttk.Label(repo_frame, text="访问令牌:").grid(row=3, column=0, sticky=tk.W, pady=2)
        self.token_entry = ttk.Entry(repo_frame, textvariable=self.token_var, width=30, show="*")
        self.token_entry.grid(row=3, column=1, pady=2)
        ttk.Button(repo_frame, text="?", command=self.show_token_help, width=3).grid(row=3, column=2, padx=5)
        
# 本地路径
        path_frame = ttk.LabelFrame(main_frame, text="本地项目路径", padding="10")
        path_frame.grid(row=4, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        
        ttk.Entry(path_frame, textvariable=self.local_path_var, width=50).grid(row=0, column=0, sticky=(tk.W, tk.E))
        ttk.Button(path_frame, text="浏览", command=self.browse_folder).grid(row=0, column=1, padx=5)
        path_frame.columnconfigure(0, weight=1)
        
        # 提交信息
        commit_frame = ttk.LabelFrame(main_frame, text="提交信息", padding="10")
        commit_frame.grid(row=5, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        
        ttk.Label(commit_frame, text="提交信息:").grid(row=0, column=0, sticky=tk.W, pady=2)
        ttk.Entry(commit_frame, textvariable=self.commit_msg_var, width=50).grid(row=0, column=0, sticky=(tk.W, tk.E), pady=2)
        commit_frame.columnconfigure(0, weight=1)
        
        # 远程仓库管理
        remote_frame = ttk.LabelFrame(main_frame, text="远程仓库管理", padding="10")
        remote_frame.grid(row=6, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        
        ttk.Label(remote_frame, text="选择远程仓库:").grid(row=0, column=0, sticky=tk.W, pady=2)
        self.remote_combo = ttk.Combobox(remote_frame, textvariable=self.remote_var, width=40, state="readonly")
        self.remote_combo.grid(row=0, column=1, sticky=(tk.W, tk.E), pady=2, padx=5)
        
        ttk.Button(remote_frame, text="刷新", command=self.load_remotes, width=8).grid(row=0, column=2, padx=5)
        ttk.Button(remote_frame, text="添加远程", command=self.add_remote, width=10).grid(row=0, column=3, padx=5)
        ttk.Button(remote_frame, text="编辑名称", command=self.edit_remote_name, width=10).grid(row=0, column=4, padx=5)
        ttk.Button(remote_frame, text="编辑URL", command=self.edit_remote_url, width=10).grid(row=0, column=5, padx=5)
        ttk.Button(remote_frame, text="删除远程", command=self.remove_remote, width=10).grid(row=0, column=6, padx=5)
        remote_frame.columnconfigure(1, weight=1)
        
        # 提交信息
        commit_frame = ttk.LabelFrame(main_frame, text="提交信息", padding="10")
        commit_frame.grid(row=5, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        
        ttk.Label(commit_frame, text="提交信息:").grid(row=0, column=0, sticky=tk.W, pady=2)
        ttk.Entry(commit_frame, textvariable=self.commit_msg_var, width=50).grid(row=0, column=0, sticky=(tk.W, tk.E), pady=2)
        commit_frame.columnconfigure(0, weight=1)
        
        # 操作按钮
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=7, column=0, columnspan=3, pady=20)
        
        ttk.Button(button_frame, text="初始化仓库", command=self.init_repo).grid(row=0, column=0, padx=5)
        ttk.Button(button_frame, text="添加所有文件", command=self.add_files).grid(row=0, column=1, padx=5)
        ttk.Button(button_frame, text="提交到本地", command=self.commit_local).grid(row=0, column=2, padx=5)
        ttk.Button(button_frame, text="推送到远程", command=self.push_remote).grid(row=0, column=3, padx=5)
        ttk.Button(button_frame, text="一键提交", command=self.one_click_commit).grid(row=0, column=4, padx=5)
        
        # 输出日志
        log_frame = ttk.LabelFrame(main_frame, text="操作日志", padding="10")
        log_frame.grid(row=8, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        log_frame.columnconfigure(0, weight=1)
        log_frame.rowconfigure(0, weight=1)
        
        self.log_text = scrolledtext.ScrolledText(log_frame, height=15, width=80)
        self.log_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(8, weight=1)
        
        # 绑定用户名变化事件
        self.username_var.trace('w', self.on_username_change)
        
        # 自动检测当前路径
        self.auto_detect_path()
        
        # 加载保存的配置（现在UI元素已经创建）
        self.load_config()
        
        # 加载远程仓库列表
        self.load_remotes()
        
    def auto_detect_path(self):
        """自动检测当前路径"""
        current_dir = os.getcwd()
        if os.path.exists(os.path.join(current_dir, '.git')):
            self.local_path_var.set(current_dir)
            self.log(f"自动检测到Git仓库: {current_dir}")
        else:
            self.local_path_var.set(current_dir)
            self.log(f"当前路径: {current_dir}")
            
    def browse_folder(self):
        """浏览文件夹"""
        folder = filedialog.askdirectory(initialdir=self.local_path_var.get())
        if folder:
            self.local_path_var.set(folder)
            self.log(f"选择路径: {folder}")
            
    def log(self, message):
        """添加日志"""
        self.log_text.insert(tk.END, f"[{self.get_time()}] {message}\n")
        self.log_text.see(tk.END)
        self.root.update()
        
    def get_time(self):
        """获取当前时间"""
        import datetime
        return datetime.datetime.now().strftime("%H:%M:%S")
        
    def show_token_help(self):
        """显示令牌帮助"""
        help_text = """GitHub访问令牌获取:
1. 登录GitHub -> Settings -> Developer settings -> Personal access tokens
2. 生成新令牌，选择repo权限

Gitee访问令牌获取:
1. 登录Gitee -> 设置 -> 安全设置 -> 私人令牌
2. 生成新令牌，选择projects权限

令牌将用作密码进行认证"""
        messagebox.showinfo("访问令牌帮助", help_text)
        
    def load_remotes(self):
        """加载远程仓库列表"""
        work_dir = self.local_path_var.get()
        self.remotes_list = []
        
        try:
            result = subprocess.run("git remote -v", shell=True, cwd=work_dir, 
                                  capture_output=True, text=True, encoding='utf-8')
            
            if result.returncode == 0:
                lines = result.stdout.strip().split('\n')
                for line in lines:
                    if line.strip():
                        parts = line.split()
                        if len(parts) >= 2:
                            remote_name = parts[0]
                            remote_url = parts[1]
                            self.remotes_list.append(f"{remote_name} ({remote_url})")
                
                if self.remotes_list:
                    self.remote_combo['values'] = self.remotes_list
                    if not self.remote_var.get() and self.remotes_list:
                        self.remote_var.set(self.remotes_list[0])
                    self.log(f"已加载 {len(self.remotes_list)} 个远程仓库")
                else:
                    self.remote_combo['values'] = []
                    self.remote_var.set("")
                    self.log("未找到远程仓库")
            else:
                self.log("获取远程仓库列表失败")
        except Exception as e:
            self.log(f"加载远程仓库出错: {str(e)}")
            
    def add_remote(self):
        """添加远程仓库"""
        username = self.username_var.get().strip()
        repo_name = self.repo_name_var.get().strip()
        
        if not username:
            messagebox.showerror("错误", "请填写用户名")
            return
            
        if not repo_name:
            messagebox.showerror("错误", "请填写仓库名")
            return
            
        repo_url = self.get_repo_url()
        if not repo_url:
            messagebox.showerror("错误", "无法生成仓库URL")
            return
            
        remote_name = f"{self.platform_var.get().lower()}-origin"
        
        result = messagebox.askyesno("确认", f"要添加远程仓库吗？\n名称: {remote_name}\nURL: {repo_url}")
        if result:
            work_dir = self.local_path_var.get()
            if self.run_git_command(f"git remote add {remote_name} {repo_url}", work_dir):
                self.log(f"远程仓库添加成功: {remote_name}")
                self.load_remotes()
            else:
                self.log("远程仓库添加失败")
                
    def remove_remote(self):
        """删除远程仓库"""
        selected = self.remote_var.get()
        if not selected:
            messagebox.showerror("错误", "请先选择要删除的远程仓库")
            return
            
        remote_name = selected.split(' (')[0]
        result = messagebox.askyesno("确认", f"确定要删除远程仓库 '{remote_name}' 吗？")
        if result:
            work_dir = self.local_path_var.get()
            if self.run_git_command(f"git remote remove {remote_name}", work_dir):
                self.log(f"远程仓库删除成功: {remote_name}")
                self.load_remotes()
            else:
                self.log("远程仓库删除失败")
                
    def edit_remote_url(self):
        """编辑远程仓库URL"""
        selected = self.remote_var.get()
        if not selected:
            messagebox.showerror("错误", "请先选择要编辑的远程仓库")
            return
            
        remote_name = selected.split(' (')[0]
        current_url = selected.split(' (')[1].rstrip(')')
        
        # 创建编辑对话框
        dialog = tk.Toplevel(self.root)
        dialog.title(f"编辑远程仓库 - {remote_name}")
        dialog.geometry("600x150")
        dialog.resizable(True, True)
        dialog.transient(self.root)
        dialog.grab_set()
        
        # 居中显示
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (dialog.winfo_width() // 2)
        y = (dialog.winfo_screenheight() // 2) - (dialog.winfo_height() // 2)
        dialog.geometry(f"+{x}+{y}")
        
        # 输入框
        ttk.Label(dialog, text=f"远程仓库名称: {remote_name}").grid(row=0, column=0, padx=10, pady=10, sticky=tk.W)
        ttk.Label(dialog, text="仓库URL:").grid(row=1, column=0, padx=10, pady=5, sticky=tk.W)
        
        url_var = tk.StringVar(value=current_url)
        url_entry = ttk.Entry(dialog, textvariable=url_var, width=60)
        url_entry.grid(row=1, column=1, padx=10, pady=5, sticky=(tk.W, tk.E))
        
        # 按钮
        button_frame = ttk.Frame(dialog)
        button_frame.grid(row=2, column=0, columnspan=2, pady=10)
        
        def save_changes():
            new_url = url_var.get().strip()
            if not new_url:
                messagebox.showerror("错误", "URL不能为空")
                return
                
            work_dir = self.local_path_var.get()
            if self.run_git_command(f"git remote set-url {remote_name} {new_url}", work_dir):
                self.log(f"远程仓库URL更新成功: {remote_name} -> {new_url}")
                self.load_remotes()
                dialog.destroy()
            else:
                self.log("远程仓库URL更新失败")
                
        def cancel():
            dialog.destroy()
            
        ttk.Button(button_frame, text="保存", command=save_changes).grid(row=0, column=0, padx=5)
        ttk.Button(button_frame, text="取消", command=cancel).grid(row=0, column=1, padx=5)
        
        dialog.columnconfigure(1, weight=1)
        url_entry.focus()
        url_entry.select_range(0, tk.END)
        
    def load_config(self):
        """加载保存的配置"""
        import json
        import os
        
        config_file = os.path.join(os.path.dirname(__file__), 'git_config.json')
        try:
            if os.path.exists(config_file):
                with open(config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    self.user_tokens = config.get('user_tokens', {})
                    
                    # 设置默认认证方式
                    if config.get('last_auth_method'):
                        self.auth_method_var.set(config['last_auth_method'])
                    
                    # 设置默认用户名
                    if config.get('last_username'):
                        self.username_var.set(config['last_username'])
                        # 设置对应的令牌
                        if config['last_username'] in self.user_tokens:
                            self.token_var.set(self.user_tokens[config['last_username']])
                    
                    # 设置其他默认值
                    if config.get('last_repo'):
                        self.repo_name_var.set(config['last_repo'])
                    if config.get('last_branch'):
                        self.branch_var.set(config['last_branch'])
                    if config.get('last_platform'):
                        self.platform_var.set(config['last_platform'])
                        
            # 初始化认证方式UI状态（延迟调用，确保UI元素已创建）
            self.root.after(100, self.on_auth_method_change)
        except Exception as e:
            if hasattr(self, 'log_text') and self.log_text:
                self.log(f"加载配置失败: {str(e)}")
            
    def save_config(self):
        """保存配置"""
        import json
        import os
        
        config_file = os.path.join(os.path.dirname(__file__), 'git_config.json')
        try:
            # 保存当前用户的令牌（仅在Token模式下）
            current_username = self.username_var.get().strip()
            current_token = self.token_var.get().strip()
            current_auth_method = self.auth_method_var.get()
            
            if current_username and current_token and current_auth_method == "Token":
                self.user_tokens[current_username] = current_token
            
            config = {
                'user_tokens': self.user_tokens,
                'last_auth_method': current_auth_method,
                'last_username': current_username,
                'last_repo': self.repo_name_var.get(),
                'last_branch': self.branch_var.get(),
                'last_platform': self.platform_var.get()
            }
            
            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, ensure_ascii=False, indent=2)
        except Exception as e:
            self.log(f"保存配置失败: {str(e)}")
            
    def on_username_change(self, *args):
        """用户名变化时的处理"""
        current_username = self.username_var.get().strip()
        
        # 保存之前用户的令牌
        if hasattr(self, '_last_username') and self._last_username:
            last_token = self.token_var.get().strip()
            if last_token:
                self.user_tokens[self._last_username] = last_token
        
        # 切换到新用户的令牌
        if current_username in self.user_tokens:
            self.token_var.set(self.user_tokens[current_username])
        else:
            self.token_var.set("")
        
        self._last_username = current_username
        
        # 自动保存配置
        self.save_config()
        
    def edit_remote_name(self):
        """编辑远程仓库名称"""
        selected = self.remote_var.get()
        if not selected:
            messagebox.showerror("错误", "请先选择要编辑的远程仓库")
            return
            
        old_name = selected.split(' (')[0]
        current_url = selected.split(' (')[1].rstrip(')')
        
        # 创建编辑对话框
        dialog = tk.Toplevel(self.root)
        dialog.title("编辑远程仓库名称")
        dialog.geometry("400x120")
        dialog.resizable(True, True)
        dialog.transient(self.root)
        dialog.grab_set()
        
        # 居中显示
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (dialog.winfo_width() // 2)
        y = (dialog.winfo_screenheight() // 2) - (dialog.winfo_height() // 2)
        dialog.geometry(f"+{x}+{y}")
        
        # 输入框
        ttk.Label(dialog, text=f"原名称: {old_name}").grid(row=0, column=0, padx=10, pady=10, sticky=tk.W)
        ttk.Label(dialog, text="新名称:").grid(row=1, column=0, padx=10, pady=5, sticky=tk.W)
        
        name_var = tk.StringVar(value=old_name)
        name_entry = ttk.Entry(dialog, textvariable=name_var, width=30)
        name_entry.grid(row=1, column=1, padx=10, pady=5, sticky=(tk.W, tk.E))
        
        # 按钮
        button_frame = ttk.Frame(dialog)
        button_frame.grid(row=2, column=0, columnspan=2, pady=10)
        
        def save_changes():
            new_name = name_var.get().strip()
            if not new_name:
                messagebox.showerror("错误", "名称不能为空")
                return
                
            if new_name == old_name:
                dialog.destroy()
                return
                
            work_dir = self.local_path_var.get()
            if self.run_git_command(f"git remote rename {old_name} {new_name}", work_dir):
                self.log(f"远程仓库名称更新成功: {old_name} -> {new_name}")
                self.load_remotes()
                dialog.destroy()
            else:
                self.log("远程仓库名称更新失败")
                
        def cancel():
            dialog.destroy()
            
        ttk.Button(button_frame, text="保存", command=save_changes).grid(row=0, column=0, padx=5)
        ttk.Button(button_frame, text="取消", command=cancel).grid(row=0, column=1, padx=5)
        
        dialog.columnconfigure(1, weight=1)
        name_entry.focus()
        name_entry.select_range(0, tk.END)
        
    def on_auth_method_change(self):
        """认证方式变化时的处理"""
        auth_method = self.auth_method_var.get()
        
        # 检查UI元素是否存在
        if hasattr(self, 'token_entry') and self.token_entry:
            if auth_method == "SSH":
                # SSH方式，禁用令牌输入
                self.token_entry.config(state='disabled')
                self.log("已切换到SSH认证方式，需要配置SSH密钥")
            else:
                # Token方式，启用令牌输入
                self.token_entry.config(state='normal')
                self.log("已切换到Token认证方式")
        
        # 保存配置
        if hasattr(self, 'log_text') and self.log_text:
            self.save_config()
        
        # 如果已有远程仓库，重新加载以更新URL显示
        if hasattr(self, 'remotes_list') and self.remotes_list and hasattr(self, 'log_text') and self.log_text:
            self.load_remotes()
        
    def get_repo_url(self):
        """获取仓库URL（不包含令牌）"""
        platform = self.platform_var.get()
        username = self.username_var.get().strip()
        repo_name = self.repo_name_var.get().strip()
        auth_method = self.auth_method_var.get()
        
        if not username or not repo_name:
            return None
            
        if auth_method == "SSH":
            if platform == "GitHub":
                return f"git@github.com:{username}/{repo_name}.git"
            else:
                return f"git@gitee.com:{username}/{repo_name}.git"
        else:  # HTTPS with Token
            if platform == "GitHub":
                return f"https://github.com/{username}/{repo_name}.git"
            else:
                return f"https://gitee.com/{username}/{repo_name}.git"
            
    def get_auth_repo_url(self):
        """获取带认证的仓库URL（用于推送）"""
        auth_method = self.auth_method_var.get()
        
        # SSH方式直接返回原始URL，不需要认证
        if auth_method == "SSH":
            return self.get_repo_url()
        
        # HTTPS方式需要添加令牌
        platform = self.platform_var.get()
        username = self.username_var.get().strip()
        repo_name = self.repo_name_var.get().strip()
        token = self.token_var.get().strip()
        
        if not username or not repo_name:
            return None
            
        if not token:
            return self.get_repo_url()  # 如果没有令牌，返回普通URL
            
        if platform == "GitHub":
            return f"https://{username}:{token}@github.com/{username}/{repo_name}.git"
        else:
            return f"https://{username}:{token}@gitee.com/{username}/{repo_name}.git"
            
    def run_git_command(self, command, work_dir=None):
        """运行Git命令"""
        try:
            # 显示执行的命令
            self.log(f"执行命令: {command}")
            
            if work_dir:
                result = subprocess.run(command, shell=True, cwd=work_dir, 
                                      capture_output=True, text=True, encoding='utf-8')
            else:
                result = subprocess.run(command, shell=True, 
                                      capture_output=True, text=True, encoding='utf-8')
            
            if result.stdout:
                self.log(result.stdout.strip())
            if result.stderr:
                self.log(f"错误: {result.stderr.strip()}")
                
            return result.returncode == 0
        except Exception as e:
            self.log(f"执行命令失败: {str(e)}")
            return False
            
    def init_repo(self):
        """初始化仓库"""
        def run_init():
            self.log("开始初始化Git仓库...")
            work_dir = self.local_path_var.get()
            
            if not os.path.exists(work_dir):
                self.log("错误: 路径不存在")
                return
                
            # 初始化仓库
            if self.run_git_command("git init", work_dir):
                self.log("Git仓库初始化成功")
                
                # 添加远程仓库
                repo_url = self.get_repo_url()
                if repo_url:
                    if self.run_git_command(f"git remote add origin {repo_url}", work_dir):
                        self.log(f"远程仓库添加成功: {self.platform_var.get()}")
                    else:
                        self.log("远程仓库添加失败，可能已存在")
                else:
                    self.log("请填写用户名和仓库名")
                    
        threading.Thread(target=run_init, daemon=True).start()
        
    def add_files(self):
        """添加所有文件"""
        def run_add():
            self.log("开始添加所有文件...")
            work_dir = self.local_path_var.get()
            
            if self.run_git_command("git add .", work_dir):
                self.log("文件添加成功")
            else:
                self.log("文件添加失败")
                
        threading.Thread(target=run_add, daemon=True).start()
        
    def commit_local(self):
        """提交到本地仓库"""
        def run_commit():
            self.log("开始提交到本地仓库...")
            work_dir = self.local_path_var.get()
            commit_msg = self.commit_msg_var.get()
            
            if not commit_msg:
                self.log("请输入提交信息")
                return
                
            if self.run_git_command(f'git commit -m "{commit_msg}"', work_dir):
                self.log("本地提交成功")
            else:
                self.log("本地提交失败")
                
        threading.Thread(target=run_commit, daemon=True).start()
        
    def push_remote(self):
        """推送到远程仓库"""
        def run_push():
            self.log("开始推送到远程仓库...")
            work_dir = self.local_path_var.get()
            branch = self.branch_var.get()
            auth_method = self.auth_method_var.get()
            
            # 获取选择的远程仓库
            selected_remote = self.remote_var.get()
            if not selected_remote:
                self.log("请先选择远程仓库")
                return
                
            remote_name = selected_remote.split(' (')[0]
            remote_url = selected_remote.split(' (')[1].rstrip(')')
            
            # 设置分支
            self.run_git_command(f"git branch -M {branch}", work_dir)
            
            # SSH方式直接推送，Token方式需要临时设置认证URL
            if auth_method == "SSH":
                self.log("使用SSH方式推送...")
                push_success = self.run_git_command(f"git push -u {remote_name} {branch}", work_dir)
            else:
                # 临时设置带认证的URL进行推送
                auth_url = self.get_auth_repo_url()
                if auth_url and auth_url != remote_url:
                    self.log(f"临时设置认证URL进行推送...")
                    self.run_git_command(f"git remote set-url {remote_name} {auth_url}", work_dir)
                
                # 推送
                push_success = self.run_git_command(f"git push -u {remote_name} {branch}", work_dir)
                
                # 恢复原始URL（不包含令牌）
                if auth_url and auth_url != remote_url:
                    self.log(f"恢复原始URL...")
                    self.run_git_command(f"git remote set-url {remote_name} {remote_url}", work_dir)
            
            if push_success:
                self.log(f"推送到远程仓库 {remote_name} 成功")
                if 'github.com' in remote_url or 'github.com' in remote_url:
                    # 显示HTTP URL而不是SSH URL
                    username = self.username_var.get().strip()
                    repo_name = self.repo_name_var.get().strip()
                    if 'github.com' in remote_url:
                        self.log(f"仓库地址: https://github.com/{username}/{repo_name}")
                    else:
                        self.log(f"仓库地址: https://gitee.com/{username}/{repo_name}")
            else:
                if auth_method == "SSH":
                    self.log("SSH推送失败，请检查SSH密钥配置")
                else:
                    self.log("Token推送失败，请检查认证信息和远程仓库配置")
                
        threading.Thread(target=run_push, daemon=True).start()
        
    def one_click_commit(self):
        """一键提交"""
        def run_one_click():
            self.log("开始一键提交...")
            
            # 检查必要信息
            if not self.username_var.get() or not self.repo_name_var.get():
                self.log("请填写用户名和仓库名")
                return
                
            auth_method = self.auth_method_var.get()
            if auth_method == "Token" and not self.token_var.get():
                self.log("Token方式下请填写访问令牌")
                return
                
            work_dir = self.local_path_var.get()
            
            # 1. 初始化仓库
            self.log("步骤1: 初始化仓库...")
            self.run_git_command("git init", work_dir)
            
            # 2. 检查并添加远程仓库
            repo_url = self.get_repo_url()  # 根据认证方式生成URL
            if repo_url:
                remote_name = f"{self.platform_var.get().lower()}-origin"
                self.log(f"步骤2: 添加远程仓库 {remote_name}...")
                self.log(f"仓库URL: {repo_url}")
                
                # 先删除已存在的同名远程仓库
                self.run_git_command(f"git remote remove {remote_name}", work_dir)
                # 添加新的远程仓库
                if self.run_git_command(f"git remote add {remote_name} {repo_url}", work_dir):
                    self.log(f"远程仓库添加成功: {remote_name}")
                    self.load_remotes()
                    # 自动选择新添加的远程仓库
                    for remote in self.remotes_list:
                        if remote.startswith(remote_name):
                            self.remote_var.set(remote)
                            break
            
            # 3. 添加所有文件
            self.log("步骤3: 添加文件...")
            self.run_git_command("git add .", work_dir)
            
            # 4. 提交到本地
            self.log("步骤4: 本地提交...")
            commit_msg = self.commit_msg_var.get()
            self.run_git_command(f'git commit -m "{commit_msg}"', work_dir)
            
            # 5. 推送到远程
            self.log("步骤5: 推送到远程...")
            branch = self.branch_var.get()
            self.run_git_command(f"git branch -M {branch}", work_dir)
            
            # 使用选择的远程仓库或新添加的远程仓库
            selected_remote = self.remote_var.get()
            if selected_remote:
                remote_name = selected_remote.split(' (')[0]
            else:
                remote_name = f"{self.platform_var.get().lower()}-origin"
            
            # SSH方式直接推送，Token方式需要临时设置认证URL
            if auth_method == "SSH":
                self.log("使用SSH方式推送...")
                push_success = self.run_git_command(f"git push -u {remote_name} {branch}", work_dir)
            else:
                # 临时设置带认证的URL进行推送
                auth_url = self.get_auth_repo_url()
                if auth_url and auth_url != repo_url:
                    self.log(f"临时设置认证URL进行推送...")
                    self.run_git_command(f"git remote set-url {remote_name} {auth_url}", work_dir)
                
                # 推送
                push_success = self.run_git_command(f"git push -u {remote_name} {branch}", work_dir)
                
                # 恢复原始URL（不包含令牌）
                if auth_url and auth_url != repo_url:
                    self.log(f"恢复原始URL...")
                    self.run_git_command(f"git remote set-url {remote_name} {repo_url}", work_dir)
            
            if push_success:
                self.log("=== 一键提交完成 ===")
                # 显示HTTP访问地址
                username = self.username_var.get().strip()
                repo_name = self.repo_name_var.get().strip()
                if self.platform_var.get() == "GitHub":
                    self.log(f"访问地址: https://github.com/{username}/{repo_name}")
                else:
                    self.log(f"访问地址: https://gitee.com/{username}/{repo_name}")
            else:
                if auth_method == "SSH":
                    self.log("=== 一键提交失败（SSH）===")
                else:
                    self.log("=== 一键提交失败（Token）===")
                
        threading.Thread(target=run_one_click, daemon=True).start()

def main():
    root = tk.Tk()
    app = GitUploaderGUI(root)
    
    # 绑定关闭事件，保存配置
    def on_closing():
        app.save_config()
        root.destroy()
    
    root.protocol("WM_DELETE_WINDOW", on_closing)
    root.mainloop()

if __name__ == "__main__":
    main()