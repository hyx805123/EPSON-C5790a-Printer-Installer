import tkinter as tk
from tkinter import ttk, messagebox
import subprocess
import os
import ctypes
import sys
import threading
import re
import webbrowser
import socket

VERSION = "1.3"


def is_admin():
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False


def is_valid_ipv4(ip):
    pattern = r"^(?:(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.){3}(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)$"
    return re.match(pattern, ip) is not None


class PrinterInstallerApp:
    def __init__(self, root):
        self.root = root
        self.root.title(f"EPSON WF-C5890 打印机安装器 v{VERSION}")
        self.root.geometry("520x540")
        self.root.resizable(False, False)

        # 处理路径逻辑 (必须最先执行)
        if getattr(sys, 'frozen', False):
            self.base_path = sys._MEIPASS
        else:
            self.base_path = os.getcwd()

        # 加载图标 (优先 ico，备用 png)
        self._load_icon()

        # 占位符示例（不预填，要求用户手动输入）
        self.example_ip = "例如: 10.250.8.240"
        self.old_ip = "10.30.56.230"
        self.example_name = "例如: XX办-A4"
        self.driver_name = "EPSON WF-C5890 Series PS"

        # C5890 驱动 INF 文件路径
        self.inf_path = os.path.join(
            self.base_path, "C5890_x64", "E_5F01BPE.INF"
        )

        self.setup_ui()

    def _load_icon(self):
        """加载窗口图标，优先使用 .ico 格式（Windows 原生支持），备用 .png"""
        ico_path = os.path.join(self.base_path, "icon.ico")
        png_path = os.path.join(self.base_path, "icon.png")
        try:
            if os.path.exists(ico_path):
                self.root.iconbitmap(ico_path)
                self.root.iconbitmap(default=ico_path)
            elif os.path.exists(png_path):
                self.icon_img = tk.PhotoImage(file=png_path)
                self.root.iconphoto(False, self.icon_img)
        except Exception as e:
            print(f"Icon load failed: {e}")

    def setup_ui(self):
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # 标题
        title_label = ttk.Label(
            main_frame,
            text="EPSON WF-C5890 打印机一键安装",
            font=("Microsoft YaHei", 16, "bold"),
        )
        title_label.pack(pady=(0, 5))

        # 副标题
        subtitle_label = ttk.Label(
            main_frame,
            text="驱动已内置 | PostScript 驱动",
            font=("Microsoft YaHei", 10),
            foreground="gray",
        )
        subtitle_label.pack(pady=(0, 20))

        # --- 配置区域 ---
        config_frame = ttk.LabelFrame(main_frame, text=" 配置信息 ", padding=15)
        config_frame.pack(fill=tk.X, pady=(0, 10))

        # IP 地址输入
        ip_frame = ttk.Frame(config_frame)
        ip_frame.pack(fill=tk.X, pady=5)
        ttk.Label(ip_frame, text="打印机 IP 地址:", font=("Microsoft YaHei", 10)).pack(side=tk.LEFT)
        self.ip_entry = ttk.Entry(ip_frame, font=("Microsoft YaHei", 10), foreground="gray")
        self.ip_entry.insert(0, self.example_ip)
        self.ip_entry.pack(side=tk.RIGHT, expand=True, fill=tk.X, padx=(10, 0))
        self.ip_entry.bind("<FocusIn>", lambda e: self._on_entry_focus_in(self.ip_entry, self.example_ip))
        self.ip_entry.bind("<FocusOut>", lambda e: self._on_entry_focus_out(self.ip_entry, self.example_ip))

        # 打印机名称输入
        name_frame = ttk.Frame(config_frame)
        name_frame.pack(fill=tk.X, pady=5)
        ttk.Label(name_frame, text="打印机名称:", font=("Microsoft YaHei", 10)).pack(side=tk.LEFT)
        self.name_entry = ttk.Entry(name_frame, font=("Microsoft YaHei", 10), foreground="gray")
        self.name_entry.insert(0, self.example_name)
        self.name_entry.pack(side=tk.RIGHT, expand=True, fill=tk.X, padx=(10, 0))
        self.name_entry.bind("<FocusIn>", lambda e: self._on_entry_focus_in(self.name_entry, self.example_name))
        self.name_entry.bind("<FocusOut>", lambda e: self._on_entry_focus_out(self.name_entry, self.example_name))

        # --- 进度区域 ---
        progress_frame = ttk.LabelFrame(main_frame, text=" 安装进度 ", padding=15)
        progress_frame.pack(fill=tk.X, pady=(10, 10))

        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(
            progress_frame, variable=self.progress_var, maximum=100, length=400
        )
        self.progress_bar.pack(fill=tk.X, pady=(0, 8))

        self.status_label = ttk.Label(
            progress_frame, text="就绪，点击下方按钮开始安装",
            font=("Microsoft YaHei", 9),
            wraplength=420,
        )
        self.status_label.pack(anchor=tk.W)

        # 安装按钮
        self.install_btn = ttk.Button(
            main_frame, text="开始安装", command=self.start_installation
        )
        self.install_btn.pack(pady=15)

        # --- 底部信息 ---
        info_frame = ttk.Frame(main_frame)
        info_frame.pack(side=tk.BOTTOM, fill=tk.X, pady=(10, 0))

        # IT 支持提示
        support_text = "安装失败？请通过企业微信联系 IT小助手 提交工单"
        support_label = ttk.Label(
            info_frame,
            text=support_text,
            font=("Microsoft YaHei", 9, "underline"),
            foreground="blue",
            cursor="hand2",
        )
        support_label.pack()
        support_label.bind(
            "<Button-1>", lambda e: webbrowser.open("https://zkh.yqcloud.com")
        )

        # 版本与版权
        copyright_text = (
            f"v{VERSION} | Builder: yingxiang.he | E-Mail: yingxiang.he@zkh.com"
        )
        copyright_label = ttk.Label(
            info_frame, text=copyright_text, font=("Microsoft YaHei", 8), foreground="gray"
        )
        copyright_label.pack(pady=(5, 0))

    def _on_entry_focus_in(self, entry, placeholder):
        """输入框获得焦点时，清除占位符"""
        if entry.get() == placeholder:
            entry.delete(0, tk.END)
            entry.config(foreground="black")

    def _on_entry_focus_out(self, entry, placeholder):
        """输入框失去焦点时，若为空则恢复占位符"""
        if not entry.get().strip():
            entry.insert(0, placeholder)
            entry.config(foreground="gray")

    def _get_entry_value(self, entry, placeholder):
        """获取输入框实际值，占位符视为空"""
        val = entry.get().strip()
        return "" if val == placeholder else val

    def update_status(self, text, progress):
        self.status_label.config(text=text)
        self.progress_var.set(progress)
        self.root.update_idletasks()

    def run_powershell(self, command, timeout=60):
        """执行 PowerShell 命令，带超时保护（默认 60 秒）"""
        kwargs = dict(capture_output=True, text=True, timeout=timeout)
        if os.name == "nt":
            kwargs["creationflags"] = subprocess.CREATE_NO_WINDOW
        try:
            result = subprocess.run(
                ["powershell", "-Command", command], **kwargs
            )
        except TypeError:
            # 某些打包环境下 creationflags 不支持，降级重试
            kwargs.pop("creationflags", None)
            result = subprocess.run(
                ["powershell", "-Command", command], **kwargs
            )
        except subprocess.TimeoutExpired:
            print(f"Command timed out ({timeout}s): {command}")
            return False, f"命令执行超时（{timeout}秒）"
        if result.returncode != 0:
            print(f"Error executing command: {command}\nError: {result.stderr}")
            return False, result.stderr
        return True, result.stdout

    def run_ping(self, ip):
        """检测打印机网络连通性（TCP 端口 + ping 双重检测）"""
        # 方法1: Python socket TCP 端口检测（最快，不依赖子进程）
        for port in (9100, 631, 80, 443):
            try:
                s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                s.settimeout(3)
                result = s.connect_ex((ip, port))
                s.close()
                if result == 0:
                    return True
            except Exception:
                pass

        # 方法2: os.system ping（不捕获输出，与 cmd 行为完全一致）
        try:
            ret = os.system(f'ping -n 2 -w 2000 {ip} >nul 2>&1')
            if ret == 0:
                return True
        except Exception:
            pass

        return False

    def start_installation(self):
        if not is_admin():
            messagebox.showerror(
                "权限不足",
                "请以管理员权限运行此程序！\n右键点击程序 → 选择「以管理员身份运行」。",
            )
            return

        ip = self._get_entry_value(self.ip_entry, self.example_ip)
        name = self._get_entry_value(self.name_entry, self.example_name)

        if not ip or not name:
            messagebox.showwarning(
                "输入不完整",
                "请填写打印机 IP 地址和打印机名称。\n\n"
                f"IP 地址示例: 10.250.8.240\n"
                f"名称示例: XX办-A4",
            )
            return

        if not is_valid_ipv4(ip):
            messagebox.showerror(
                "IP 格式错误",
                f"您输入的 IP 地址「{ip}」格式不正确。\n请输入有效的 IPv4 地址，例如：10.250.8.240",
            )
            return

        self.install_btn.config(state=tk.DISABLED)
        threading.Thread(target=self.install_process, args=(ip, name), daemon=True).start()

    def install_process(self, ip, name):
        # 用于跨线程传递用户选择结果
        self._user_choice = None
        self._choice_event = threading.Event()

        try:
            # ========== Step 1: 连通性测试 ==========
            self.update_status("[1/9] 正在测试打印机网络连通性 (Ping)...", 5)
            ping_ok = self.run_ping(ip)

            if not ping_ok:
                # 弹出 YesNo 对话框，让用户选择是否终止
                self._choice_event.clear()
                self._user_choice = None
                self.root.after(0, lambda: self._ask_continue(
                    "网络不通",
                    f"无法 Ping 通打印机 ({ip})。\n\n"
                    f"可能原因：\n"
                    f"  1. 打印机未开机或未联网\n"
                    f"  2. 网线/网络未连接\n"
                    f"  3. 当前电脑与打印机不在同一网段\n"
                    f"  4. 防火墙阻止了 ICMP 请求\n\n"
                    f"点击「是」继续尝试安装\n"
                    f"点击「否」终止安装",
                ))
                # 等待用户选择，最多等 5 分钟
                self._choice_event.wait(timeout=300)
                if not self._user_choice:
                    self.update_status("用户选择终止安装（网络不通）。", 0)
                    return

            # ========== Step 2: 检查驱动文件 ==========
            self.update_status("[2/9] 正在检查驱动文件完整性...", 10)
            if not os.path.exists(self.inf_path):
                self.root.after(
                    0,
                    lambda: messagebox.showerror(
                        "驱动文件缺失 - 安装终止",
                        f"找不到核心驱动文件:\n{self.inf_path}\n\n"
                        f"安装包可能不完整或已损坏。\n"
                        f"请联系 IT 支持获取完整的安装包。\n\n"
                        f"安装已终止。",
                    ),
                )
                self.update_status("驱动文件缺失，安装已终止。", 0)
                return

            # 检查 WINX64 目录下的关键文件
            winx64_dir = os.path.join(self.base_path, "C5890_x64", "WINX64")
            if not os.path.isdir(winx64_dir):
                self.root.after(
                    0,
                    lambda: messagebox.showerror(
                        "驱动目录缺失 - 安装终止",
                        f"找不到 x64 驱动目录:\n{winx64_dir}\n\n"
                        f"安装包可能不完整。\n"
                        f"安装已终止。",
                    ),
                )
                self.update_status("驱动目录缺失，安装已终止。", 0)
                return

            # ========== Step 3: 清理旧打印机和相关端口 ==========
            self.update_status("[3/9] 正在清理旧打印机及端口（避免冲突）...", 20)

            ips_to_cleanup = list(set([self.old_ip, ip]))

            for target_ip in ips_to_cleanup:
                # 删除使用该 IP 或名称相同的打印机
                cleanup_printer_cmd = (
                    f"Get-Printer | Where-Object {{ $_.PortName -like '*{target_ip}*' -or $_.Name -eq '{name}' }} | "
                    f"ForEach-Object {{ Remove-Printer -Name $_.Name -ErrorAction SilentlyContinue }}"
                )
                self.run_powershell(cleanup_printer_cmd)

                # 删除所有指向该 IP 的端口
                cleanup_port_cmd = (
                    f"Get-PrinterPort | Where-Object {{ $_.PrinterHostAddress -eq '{target_ip}' -or $_.Name -eq '{target_ip}' -or $_.Name -eq 'IP_{target_ip}' }} | "
                    f"ForEach-Object {{ Remove-PrinterPort -Name $_.Name -ErrorAction SilentlyContinue }}"
                )
                self.run_powershell(cleanup_port_cmd)

            # ========== Step 4: 创建 TCP/IP 端口 ==========
            self.update_status(f"[4/9] 正在创建 TCP/IP 端口: {ip}...", 40)
            port_name = ip
            cmd_port = (
                f"Add-PrinterPort -Name '{port_name}' -PrinterHostAddress '{ip}' -ErrorAction SilentlyContinue"
            )
            success, err = self.run_powershell(cmd_port)
            if not success:
                self.root.after(
                    0,
                    lambda: messagebox.showerror(
                        "端口创建失败 - 安装终止",
                        f"无法创建 TCP/IP 端口: {port_name}\n\n"
                        f"错误信息: {err}\n\n"
                        f"可能原因：\n"
                        f"  1. 端口名称已被占用\n"
                        f"  2. 权限不足\n\n"
                        f"安装已终止。",
                    ),
                )
                self.update_status("端口创建失败，安装已终止。", 0)
                return

            # ========== Step 5: 安装驱动到驱动库 ==========
            self.update_status("[5/9] 正在安装打印机驱动 (pnputil)...", 55)
            cmd_pnputil = f"pnputil /add-driver '{self.inf_path}' /install"
            success, output = self.run_powershell(cmd_pnputil)
            if not success and "success" not in output.lower() and "added" not in output.lower():
                self.root.after(
                    0,
                    lambda: messagebox.showwarning(
                        "驱动安装警告",
                        f"pnputil 执行返回异常:\n{output}\n{err if not success else ''}\n\n"
                        f"程序将继续尝试后续步骤...",
                    ),
                )

            # ========== Step 6: 注册打印机驱动 ==========
            self.update_status("[6/9] 正在注册打印机驱动...", 65)
            cmd_drv = f"Add-PrinterDriver -Name '{self.driver_name}'"
            success, err = self.run_powershell(cmd_drv)
            if not success:
                # 驱动可能已注册，不一定是致命错误
                if "already exists" not in str(err).lower() and "已存在" not in str(err):
                    self.root.after(
                        0,
                        lambda: messagebox.showwarning(
                            "驱动注册警告",
                            f"注册打印机驱动时出错:\n{err}\n\n"
                            f"驱动可能已通过 pnputil 自动注册。\n"
                            f"程序将继续尝试...",
                        ),
                    )

            # ========== Step 7: 添加打印机 ==========
            self.update_status(f"[7/9] 正在添加打印机: {name}...", 78)
            cmd_printer = (
                f"Add-Printer -Name '{name}' -DriverName '{self.driver_name}' -PortName '{port_name}'"
            )
            success, err = self.run_powershell(cmd_printer)
            if not success:
                self.root.after(
                    0,
                    lambda: messagebox.showerror(
                        "添加打印机失败 - 安装终止",
                        f"无法添加打印机「{name}」。\n\n"
                        f"错误信息: {err}\n\n"
                        f"可能原因：\n"
                        f"  1. 驱动未正确安装（Step 5/6 失败）\n"
                        f"  2. 端口创建失败（Step 4 失败）\n"
                        f"  3. 打印机名称包含非法字符\n\n"
                        f"安装已终止。",
                    ),
                )
                self.update_status("添加打印机失败，安装已终止。", 0)
                return

            # ========== Step 8: 禁用共享 ==========
            self.update_status("[8/9] 正在禁用打印机共享（安全加固）...", 88)
            cmd_share = f"Set-Printer -Name '{name}' -Shared $false"
            success, err = self.run_powershell(cmd_share)
            if not success:
                self.root.after(
                    0,
                    lambda: messagebox.showwarning(
                        "共享设置警告",
                        f"禁用打印机共享时出错:\n{err}\n\n"
                        f"这不影响打印机正常使用，可稍后手动设置。",
                    ),
                )

            # ========== Step 9: 设置为默认打印机 ==========
            self.update_status("[9/9] 正在设置为默认打印机...", 95)
            cmd_default = (
                f"(Get-WmiObject -Query \"SELECT * FROM Win32_Printer WHERE Name = '{name}'\").SetDefaultPrinter()"
            )
            success, err = self.run_powershell(cmd_default)
            if not success:
                # 备用方案
                cmd_default2 = f"rundll32 printui.dll,PrintUIEntry /y /n \"{name}\""
                success2, err2 = self.run_powershell(cmd_default2)
                if not success2:
                    self.root.after(
                        0,
                        lambda: messagebox.showwarning(
                            "默认打印机设置警告",
                            f"无法自动设为默认打印机:\n{err2}\n\n"
                            f"打印机已安装成功，请手动设为默认：\n"
                            f"设置 → 蓝牙和其他设备 → 打印机 → "
                            f"选择「{name}」→ 设为默认值",
                        ),
                    )

            self.update_status("安装完成！打印机已成功配置并设为默认打印机。", 100)

            # 询问打印测试页
            self.root.after(0, lambda: self.ask_test_page(name))

        except Exception as e:
            self.root.after(
                0,
                lambda: messagebox.showerror(
                    "安装异常 - 安装终止",
                    f"安装过程中发生意外错误:\n{str(e)}\n\n"
                    f"请联系 IT 支持获取帮助。\n\n"
                    f"安装已终止。",
                ),
            )
            self.update_status(f"安装异常终止: {str(e)}", 0)
        finally:
            self.root.after(0, lambda: self.install_btn.config(state=tk.NORMAL))

    def _ask_continue(self, title, message):
        """弹出 Yes/No 对话框: 是=继续, 否=终止"""
        self._user_choice = messagebox.askyesno(
            title,
            message,
            icon="warning",
        )
        self._choice_event.set()

    def ask_test_page(self, printer_name):
        if messagebox.askyesno(
            "安装成功",
            f"打印机「{printer_name}」已成功安装！\n是否现在打印测试页以验证安装？",
        ):
            cmd_test = (
                f'Invoke-CimMethod -Query "SELECT * FROM Win32_Printer WHERE Name = \'{printer_name}\'" '
                f"-MethodName PrintTestPage"
            )
            self.run_powershell(cmd_test)
            messagebox.showinfo("提示", "测试页已发送，请检查打印机输出。")


if __name__ == "__main__":
    if not is_admin():
        ctypes.windll.shell32.ShellExecuteW(
            None, "runas", sys.executable, " ".join(sys.argv), None, 1
        )
    else:
        root = tk.Tk()
        app = PrinterInstallerApp(root)
        root.mainloop()
