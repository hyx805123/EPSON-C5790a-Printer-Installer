# EPSON WF-C5890 打印机一键安装器

[← 返回项目总览](https://github.com/hyx805123/EPSON-C5790a-Printer-Installer)

## 软件简介

这是 **EPSON WF-C5890** 打印机的图形化一键安装程序，基于 [EPSON Print Installer](https://github.com/hyx805123/EPSON-C5790a-Printer-Installer) 项目构建。

内置 PostScript (PS) 驱动，支持自动完成：网络检测、驱动安装、端口创建、打印机添加、共享禁用、默认打印机设置等操作。

## 当前版本

- **最新版本**: v1.4
- **源码文件**: [printer_installer_c5890_v1.4.py](printer_installer_c5890_v1.4.py)
- **打包配置**: [EPSON_WF-C5890_一键安装器_v1.4.spec](EPSON_WF-C5890_%E4%B8%80%E9%94%AE%E5%AE%89%E8%A3%85%E5%99%A8_v1.4.spec)
- **IT 使用指南**: [EPSON_WF-C5890_IT使用指南.md](EPSON_WF-C5890_IT%E4%BD%BF%E7%94%A8%E6%8C%87%E5%8D%97.md)
- **历史版本**: [printer_installer_c5890.py](printer_installer_c5890.py) (v1.3)

## 主要功能

- **图形化操作界面**: 提供 IP 地址和打印机名称输入，无需命令行操作。
- **占位符提示**: IP 和名称使用灰色示例文字，必须手动输入真实值。
- **网络双保险检测**: TCP 端口检测 + ping 检测，避免 ICMP 被防火墙拦截导致误判。
- **驱动内置**: 已集成精简版 `C5890_x64` 驱动，单文件 exe 约 11 MB。
- **冲突自动清理**: 自动清理旧 IP 和当前 IP 关联的打印机及端口。
- **自动化配置**:
  - 自动创建标准 TCP/IP 端口（命名格式 `IP_xxx.xxx.xxx.xxx`）
  - 使用 `pnputil` 安装并注册 PostScript 驱动
  - 自动添加打印机
  - 自动禁用打印机共享
  - 安装完成后自动设为默认打印机
- **安装进度显示**: 实时展示 9 个安装步骤及进度。
- **测试页确认**: 安装完成后可选择打印测试页验证。

## 使用说明

1. **运行环境**: Windows 10 / 11 (x64)
2. **启动**: 双击运行 `dist/EPSON_WF-C5890_一键安装器_v1.4.exe`
3. **权限**: 程序启动时会请求管理员权限，请点击「是」
4. **配置**:
   - 打印机 IP 地址: 输入实际 IP，例如 `10.250.8.240`
   - 打印机名称: 输入显示名称，例如 `汉阳办-A4`、`武汉办-A4`
5. **执行**: 点击「开始安装」，等待进度条完成
6. **验证**: 安装成功后根据提示选择是否打印测试页

> ⚠️ 输入框内灰色文字仅为示例，必须手动删除后输入真实信息。

## 开发与打包

- **编程语言**: Python 3.12
- **GUI 框架**: Tkinter
- **逻辑引擎**: PowerShell
- **打包工具**: PyInstaller (单文件, UAC 管理员)

## Builder & Support

- **Builder**: yingxiang.he
- **E-Mail**: [yingxiang.he@zkh.com](mailto:yingxiang.he@zkh.com)
- **Support**: 如安装失败，请通过企业微信联系 **IT小助手** 提交 IT 桌面工单。
