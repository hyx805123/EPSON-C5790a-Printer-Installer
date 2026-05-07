import tkinter as tk
from tkinter import ttk, messagebox
import subprocess
import os
import ctypes
import sys
import threading
import re
import webbrowser

VERSION = "2.0"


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
        self.root.title(f"汉阳办 - EPSON WF-C5790a 打印机安装器 v{VERSION}")
        self.root.geometry("520x540")
        self.root.resizable(False, False)

        # 处理路径逻辑 (必须最先执行)
        if getattr(sys, 'frozen', False):
            self.base_path = sys._MEIPASS
        else:
            self.base_path = os.getcwd()

        # 加载图标 (优先 ico，备用 png)
        self._load_icon()

        # 默认值
        self.default_ip = "10.250.8.240"
        self.old_ip = "10.30.56.230"
        self.default_name = "汉阳办-A4"
        self.driver_name = "EPSON WF-C5790 Series"

        self.inf_path = os.path.join(self.base_path, "WINX64", "E_WF1SGE.INF")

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
            text="EPSON WF-C5790a 打印机一键安装",
            font=("Microsoft YaHei", 16, "bold"),
        )
        title_label.pack(pady=(0, 5))

        # 副标题
        subtitle_label = ttk.Label(
            main_frame,
            text="汉阳办专用 | 驱动已内置",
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
        self.ip_entry = ttk.Entry(ip_frame, font=("Microsoft YaHei", 10))
        self.ip_entry.insert(0, self.default_ip)
        self.ip_entry.pack(side=tk.RIGHT, expand=True, fill=tk.X, padx=(10, 0))

        # 打印机名称输入
        name_frame = ttk.Frame(config_frame)
        name_frame.pack(fill=tk.X, pady=5)
        ttk.Label(name_frame, text="打印机名称:", font=("Microsoft YaHei", 10)).pack(side=tk.LEFT)
        self.name_entry = ttk.Entry(name_frame, font=("Microsoft YaHei", 10))
        self.name_entry.insert(0, self.default_name)
        self.name_entry.pack(side=tk.RIGHT, expand=True, fill=tk.X, padx=(10, 0))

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

    def update_status(self, text, progress):
        self.status_label.config(text=text)
        self.progress_var.set(progress)
        self.root.update_idletasks()

    def run_powershell(self, command):
        result = subprocess.run(
            ["powershell", "-Command", command],
            capture_output=True,
            text=True,
            creation_flags=subprocess.CREATE_NO_WINDOW,
        )
        if result.returncode != 0:
            print(f"Error executing command: {command}\nError: {result.stderr}")
            return False, result.stderr
        return True, result.stdout

    def start_installation(self):
        if not is_admin():
            messagebox.showerror(
                "权限不足",
                "请以管理员权限运行此程序！\n右键点击程序 → 选择「以管理员身份运行」。",
            )
            return

        ip = self.ip_entry.get().strip()
        name = self.name_entry.get().strip()

        if not ip or not name:
            messagebox.showwarning(
                "输入不完整", "请填写打印机 IP 地址和打印机名称。"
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
        try:
            # Step 1: 连通性测试
            self.update_status("[1/8] 正在测试打印机网络连通性 (Ping)...", 5)
            ping_cmd = f"Test-Connection -ComputerName '{ip}' -Count 1 -Quiet"
            success, output = self.run_powershell(ping_cmd)

            if "True" not in output:
                self.root.after(
                    0,
                    lambda: messagebox.showwarning(
                        "网络提示",
                        f"无法 Ping 通打印机 ({ip})。\n"
                        f"可能原因：\n"
                        f"  1. 打印机未开机或未联网\n"
                        f"  2. 当前电脑与打印机不在同一网段\n\n"
                        f"程序将继续尝试安装...",
                    ),
                )

            # Step 2: 检查驱动文件
            self.update_status("[2/8] 正在检查驱动文件完整性...", 10)
            if not os.path.exists(self.inf_path):
                self.root.after(
                    0,
                    lambda: messagebox.showerror(
                        "驱动缺失",
                        f"找不到驱动文件: {self.inf_path}\n请联系 IT 支持获取完整的安装包。",
                    ),
                )
                return

            # Step 3: 清理旧打印机和相关端口
            self.update_status("[3/8] 正在清理旧打印机及端口（避免冲突）...", 20)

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

            # Step 4: 创建 TCP/IP 端口
            self.update_status(f"[4/8] 正在创建 TCP/IP 端口: {ip}...", 40)
            port_name = ip
            cmd_port = (
                f"Add-PrinterPort -Name '{port_name}' -PrinterHostAddress '{ip}' -ErrorAction SilentlyContinue"
            )
            success, err = self.run_powershell(cmd_port)
            if not success:
                self.root.after(
                    0,
                    lambda: messagebox.showerror(
                        "端口创建失败",
                        f"无法创建 TCP/IP 端口。\n错误信息: {err}",
                    ),
                )
                return

            # Step 5: 安装驱动到驱动库
            self.update_status("[5/8] 正在安装打印机驱动 (pnputil)...", 60)
            cmd_pnputil = f"pnputil /add-driver '{self.inf_path}' /install"
            self.run_powershell(cmd_pnputil)

            # Step 6: 注册打印机驱动
            self.update_status("[6/8] 正在注册打印机驱动...", 75)
            cmd_drv = f"Add-PrinterDriver -Name '{self.driver_name}'"
            self.run_powershell(cmd_drv)

            # Step 7: 添加打印机
            self.update_status(f"[7/8] 正在添加打印机: {name}...", 85)
            cmd_printer = (
                f"Add-Printer -Name '{name}' -DriverName '{self.driver_name}' -PortName '{port_name}'"
            )
            success, err = self.run_powershell(cmd_printer)
            if not success:
                self.root.after(
                    0,
                    lambda: messagebox.showerror(
                        "添加打印机失败",
                        f"无法添加打印机。\n错误信息: {err}\n\n请确认驱动已正确安装后重试。",
                    ),
                )
                return

            # Step 8: 禁用共享
            self.update_status("[8/8] 正在禁用打印机共享（安全加固）...", 95)
            cmd_share = f"Set-Printer -Name '{name}' -Shared $false"
            self.run_powershell(cmd_share)

            self.update_status("安装完成！打印机已成功配置。", 100)

            # 询问打印测试页
            self.root.after(0, lambda: self.ask_test_page(name))

        except Exception as e:
            self.root.after(
                0,
                lambda: messagebox.showerror(
                    "安装异常", f"安装过程中发生意外错误:\n{str(e)}\n\n请联系 IT 支持获取帮助。"
                ),
            )
        finally:
            self.root.after(0, lambda: self.install_btn.config(state=tk.NORMAL))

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
