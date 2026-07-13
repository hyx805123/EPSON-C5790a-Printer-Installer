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

VERSION = "1.4"


def is_admin():
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False


def is_valid_ipv4(ip):
    pattern = r"^(?:(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.){3}(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)$"
    return re.match(pattern, ip) is not None


def is_valid_printer_name(name):
    """校验打印机名称：不允许包含 Windows 非法字符"""
    illegal_chars = r'[\\/:*?"<>|]'
    if not name or len(name) > 64:
        return False, "名称不能为空且长度不能超过 64 个字符"
    if re.search(illegal_chars, name):
        return False, f"名称包含非法字符: \\ / : * ? \" < > |"
    return True, ""


class PrinterInstallerApp:
    def __init__(self, root):
        self.root = root
        self.root.title(f"EPSON WF-C5890 打印机安装器 v{VERSION}")
        self.root.geometry("540x580")
        self.root.resizable(False, False)

        # 处理路径逻辑
        if getattr(sys, 'frozen', False):
            self.base_path = sys._MEIPASS
        else:
            self.base_path = os.getcwd()

        # 加载图标
        self._load_icon()

        # 占位符示例（不预填，要求用户手动输入）
        self.example_ip = "例如: 10.250.8.240"
        self.old_ip = "10.30.56.230"
        self.example_name = "例如: 汉阳办-A4"
        self.driver_name = "EPSON WF-C5890 Series PS"

        # C5890 驱动 INF 文件路径
        self.inf_path = os.path.join(
            self.base_path, "C5890_x64", "E_5F01BPE.INF"
        )

        self.setup_ui()

    def _load_icon(self):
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
            text="驱动已内置 | PostScript 驱动 | 自动设为默认",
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
            wraplength=460,
        )
        self.status_label.pack(anchor=tk.W)

        # 安装按钮
        self.install_btn = ttk.Button(
            main_frame, text="  开始安装  ", command=self.start_installation
        )
        self.install_btn.pack(pady=15)

        # --- 底部信息 ---
        info_frame = ttk.Frame(main_frame)
        info_frame.pack(side=tk.BOTTOM, fill=tk.X, pady=(10, 0))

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

        copyright_text = (
            f"v{VERSION} | Builder: yingxiang.he | E-Mail: yingxiang.he@zkh.com"
        )
        copyright_label = ttk.Label(
            info_frame, text=copyright_text, font=("Microsoft YaHei", 8), foreground="gray"
        )
        copyright_label.pack(pady=(5, 0))

    def _on_entry_focus_in(self, entry, placeholder):
        if entry.get() == placeholder:
            entry.delete(0, tk.END)
            entry.config(foreground="black")

    def _on_entry_focus_out(self, entry, placeholder):
        if not entry.get().strip():
            entry.insert(0, placeholder)
            entry.config(foreground="gray")

    def _get_entry_value(self, entry, placeholder):
        val = entry.get().strip()
        return "" if val == placeholder else val

    def update_status(self, text, progress):
        self.status_label.config(text=text)
        self.progress_var.set(progress)
        self.root.update_idletasks()

    def run_powershell(self, command, timeout=60):
        """执行 PowerShell 命令，带超时保护"""
        kwargs = dict(capture_output=True, text=True, timeout=timeout)
        if os.name == "nt":
            kwargs["creationflags"] = subprocess.CREATE_NO_WINDOW
        try:
            result = subprocess.run(
                ["powershell", "-Command", command], **kwargs
            )
        except TypeError:
            kwargs.pop("creationflags", None)
            result = subprocess.run(
                ["powershell", "-Command", command], **kwargs
            )
        except subprocess.TimeoutExpired:
            return False, f"命令执行超时（{timeout}秒）"
        if result.returncode != 0:
            return False, result.stderr
        return True, result.stdout

    def check_network(self, ip):
        """检测打印机网络连通性（TCP 端口 + ping 双重检测）"""
        # 方法1: Python socket TCP 端口检测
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

        # 方法2: os.system ping（与 cmd 行为完全一致）
        # 仅允许 IP 字符通过，防止命令注入
        if re.match(r'^[\d.]+$', ip):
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
                "IP 地址示例: 10.250.8.240\n"
                "名称示例: 汉阳办-A4",
            )
            return

        if not is_valid_ipv4(ip):
            messagebox.showerror(
                "IP 格式错误",
                f"您输入的 IP 地址「{ip}」格式不正确。\n请输入有效的 IPv4 地址，例如：10.250.8.240",
            )
            return

        name_ok, name_err = is_valid_printer_name(name)
        if not name_ok:
            messagebox.showerror(
                "打印机名称无效",
                f"打印机名称「{name}」不合法。\n\n{name_err}\n\n"
                f"示例: 汉阳办-A4、武汉办-A4",
            )
            return

        self.install_btn.config(state=tk.DISABLED, text="  安装中，请稍候...  ")
        threading.Thread(target=self.install_process, args=(ip, name), daemon=True).start()

    def install_process(self, ip, name):
        self._user_choice = None
        self._choice_event = threading.Event()

        # 安装结果追踪
        warnings = []  # 非致命警告
        port_name = f"IP_{ip}"

        try:
            # ========== Step 1: 连通性测试 ==========
            self.update_status("[1/9] 正在测试打印机网络连通性...", 5)
            network_ok = self.check_network(ip)

            if not network_ok:
                self._choice_event.clear()
                self._user_choice = None
                self.root.after(0, lambda: self._ask_continue(
                    "网络不通",
                    f"无法连通打印机 ({ip})。\n\n"
                    f"可能原因：\n"
                    f"  1. 打印机未开机或未联网\n"
                    f"  2. 网线/网络未连接\n"
                    f"  3. 当前电脑与打印机不在同一网段\n"
                    f"  4. 防火墙阻止了网络请求\n\n"
                    f"点击「是」继续尝试安装\n"
                    f"点击「否」终止安装",
                ))
                self._choice_event.wait(timeout=300)
                if not self._user_choice:
                    self.update_status("用户选择终止安装（网络不通）。", 0)
                    return
                warnings.append("网络检测未通过，用户选择强制继续")

            # ========== Step 2: 检查驱动文件 ==========
            self.update_status("[2/9] 正在检查驱动文件完整性...", 10)
            if not os.path.exists(self.inf_path):
                self._show_fatal_error(
                    "驱动文件缺失",
                    f"找不到核心驱动文件:\n{self.inf_path}\n\n"
                    f"安装包可能不完整或已损坏。\n请联系 IT 支持获取完整的安装包。",
                )
                self.update_status("驱动文件缺失，安装已终止。", 0)
                return

            winx64_dir = os.path.join(self.base_path, "C5890_x64", "WINX64")
            if not os.path.isdir(winx64_dir):
                self._show_fatal_error(
                    "驱动目录缺失",
                    f"找不到 x64 驱动目录:\n{winx64_dir}\n\n"
                    f"安装包可能不完整。",
                )
                self.update_status("驱动目录缺失，安装已终止。", 0)
                return

            # ========== Step 3: 清理旧打印机和相关端口 ==========
            self.update_status("[3/9] 正在清理旧打印机及端口（避免冲突）...", 20)
            ips_to_cleanup = list(set([self.old_ip, ip]))

            for target_ip in ips_to_cleanup:
                # 删除打印机（按 IP 或名称匹配）
                cmd = (
                    f"Get-Printer | Where-Object {{ $_.PortName -like '*{target_ip}*' -or $_.Name -eq '{name}' }} | "
                    f"ForEach-Object {{ Remove-Printer -Name $_.Name -ErrorAction SilentlyContinue }}"
                )
                self.run_powershell(cmd)

                # 删除端口（同时清理标准命名和旧版命名格式）
                cmd = (
                    f"Get-PrinterPort | Where-Object {{ "
                    f"$_.PrinterHostAddress -eq '{target_ip}' -or "
                    f"$_.Name -eq '{target_ip}' -or "
                    f"$_.Name -eq 'IP_{target_ip}' "
                    f"}} | ForEach-Object {{ Remove-PrinterPort -Name $_.Name -ErrorAction SilentlyContinue }}"
                )
                self.run_powershell(cmd)

            # ========== Step 4: 创建 TCP/IP 端口 ==========
            self.update_status(f"[4/9] 正在创建端口: {port_name}...", 40)
            cmd_port = (
                f"Add-PrinterPort -Name '{port_name}' -PrinterHostAddress '{ip}' -ErrorAction Stop"
            )
            success, err = self.run_powershell(cmd_port)
            if not success:
                self._show_fatal_error(
                    "端口创建失败",
                    f"无法创建端口: {port_name}\n\n"
                    f"错误: {err}\n\n"
                    f"可能原因：端口被占用或权限不足。",
                )
                self.update_status("端口创建失败，安装已终止。", 0)
                return

            # ========== Step 5: 安装驱动到驱动库 ==========
            self.update_status("[5/9] 正在安装驱动 (pnputil)...", 55)
            cmd_pnputil = f"pnputil /add-driver '{self.inf_path}' /install"
            success, output = self.run_powershell(cmd_pnputil)
            if not success and "success" not in output.lower() and "added" not in output.lower():
                warnings.append(f"pnputil 返回异常: {output}")

            # ========== Step 6: 注册打印机驱动 ==========
            self.update_status("[6/9] 正在注册打印机驱动...", 65)
            cmd_drv = f"Add-PrinterDriver -Name '{self.driver_name}'"
            success, err = self.run_powershell(cmd_drv)
            if not success:
                if "already exists" not in str(err).lower() and "已存在" not in str(err):
                    warnings.append(f"驱动注册异常: {err}")

            # ========== Step 7: 添加打印机 ==========
            self.update_status(f"[7/9] 正在添加打印机: {name}...", 78)
            cmd_printer = (
                f"Add-Printer -Name '{name}' -DriverName '{self.driver_name}' -PortName '{port_name}'"
            )
            success, err = self.run_powershell(cmd_printer)
            if not success:
                self._show_fatal_error(
                    "添加打印机失败",
                    f"无法添加打印机「{name}」。\n\n"
                    f"错误: {err}\n\n"
                    f"可能原因：驱动未安装成功、端口异常、或名称含非法字符。",
                )
                self.update_status("添加打印机失败，安装已终止。", 0)
                return

            # ========== Step 8: 禁用共享 ==========
            self.update_status("[8/9] 正在禁用打印机共享（安全加固）...", 88)
            cmd_share = f"Set-Printer -Name '{name}' -Shared $false"
            success, err = self.run_powershell(cmd_share)
            if not success:
                warnings.append(f"禁用共享失败: {err}")

            # ========== Step 9: 设置为默认打印机 ==========
            self.update_status("[9/9] 正在设置为默认打印机...", 95)
            # 使用 CimInstance（兼容 Win10/Win11，替代已废弃的 Get-WmiObject）
            cmd_default = (
                f"(Get-CimInstance -ClassName Win32_Printer -Filter \"Name = '{name}'\")."
                f"InvokeMethod('SetDefaultPrinter', $null)"
            )
            success, err = self.run_powershell(cmd_default)
            if not success:
                # 备用方案: rundll32
                cmd_default2 = f'rundll32 printui.dll,PrintUIEntry /y /n "{name}"'
                success2, err2 = self.run_powershell(cmd_default2)
                if not success2:
                    warnings.append(
                        f"无法自动设为默认打印机。请手动操作:\n"
                        f"设置 → 蓝牙和其他设备 → 打印机 → "
                        f"选择「{name}」→ 设为默认值"
                    )

            # ========== 安装完成 ==========
            self.update_status("安装完成！打印机已成功配置并设为默认打印机。", 100)

            # 汇总弹窗
            self.root.after(0, lambda: self._show_summary(name, ip, port_name, warnings))

        except Exception as e:
            self._show_fatal_error("安装异常", f"安装过程中发生意外错误:\n{str(e)}\n\n请联系 IT 支持获取帮助。")
            self.update_status(f"安装异常终止: {str(e)}", 0)
        finally:
            self.root.after(0, lambda: self.install_btn.config(state=tk.NORMAL, text="  开始安装  "))

    def _ask_continue(self, title, message):
        self._user_choice = messagebox.askyesno(title, message, icon="warning")
        self._choice_event.set()

    def _show_fatal_error(self, title, message):
        self.root.after(
            0,
            lambda: messagebox.showerror(f"{title} - 安装终止", f"{message}\n\n安装已终止。"),
        )

    def _show_summary(self, name, ip, port_name, warnings):
        """安装完成后显示汇总弹窗"""
        if warnings:
            warn_text = "\n\n⚠ 以下非致命警告（不影响使用）:\n"
            for i, w in enumerate(warnings, 1):
                warn_text += f"  {i}. {w}\n"
        else:
            warn_text = ""

        summary = (
            f"打印机名称: {name}\n"
            f"IP 地址: {ip}\n"
            f"端口: {port_name}\n"
            f"驱动: {self.driver_name}\n"
            f"状态: ✅ 安装成功，已设为默认打印机"
            f"{warn_text}"
        )

        if messagebox.askyesno("安装完成", f"{summary}\n\n是否打印测试页验证？"):
            cmd_test = (
                f'Invoke-CimMethod -Query "SELECT * FROM Win32_Printer WHERE Name = \'{name}\'" '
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
