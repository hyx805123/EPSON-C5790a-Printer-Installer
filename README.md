# EPSON Print Installer

EPSON 打印机一键安装器集合项目。提供图形化安装界面，内置驱动，自动完成端口创建、驱动安装、打印机添加、共享禁用、默认打印机设置等操作。

## 支持型号

| 分支 | 打印机型号 | 驱动类型 | 状态 |
|------|-----------|---------|------|
| [5790](https://github.com/hyx805123/EPSON-C5790a-Printer-Installer/tree/5790) | EPSON WF-C5790a | 通用驱动 | 维护中 |
| [5890](https://github.com/hyx805123/EPSON-C5790a-Printer-Installer/tree/5890) | EPSON WF-C5890 | PostScript (PS) | 推荐使用 |

## 快速选择

- **要安装 EPSON WF-C5890？** → 切换到 [5890 分支](https://github.com/hyx805123/EPSON-C5790a-Printer-Installer/tree/5890)
- **要安装 EPSON WF-C5790a？** → 切换到 [5790 分支](https://github.com/hyx805123/EPSON-C5790a-Printer-Installer/tree/5790)

## 通用特性

- 图形化 Tkinter UI，无需命令行操作
- 驱动内置，单文件 exe 分发
- 自动清理旧打印机和冲突端口
- 自动创建 TCP/IP 端口
- 自动安装并注册打印机驱动
- 自动添加打印机
- 自动禁用打印机共享（安全加固）
- 安装完成后自动设为默认打印机
- 安装进度实时显示
- 安装完成后可打印测试页验证

## 运行环境

- Windows 10 / 11 (x64)
- 需要管理员权限

## Builder & Support

- **Builder**: yingxiang.he
- **E-Mail**: [yingxiang.he@zkh.com](mailto:yingxiang.he@zkh.com)
- **Support**: 如安装失败，请通过企业微信联系 **IT小助手** 提交 IT 桌面工单。
# EPSON WF-C5790a 打印机一键安装程序

## 软件简介
这是一个专为 **EPSON WF-C5790a** 打印机开发的图形化安装程序。它集成了打印机驱动程序，并提供了简洁的 UI 界面，旨在让用户能够快速、便捷地在 Windows 环境下完成内网 IP 打印机的安装和配置。

## 主要功能
- **图形化操作界面**: 提供直观的 IP 地址和打印机名称输入，无需命令行操作。
- **自动驱动集成**: 安装程序内部集成了 `WINX64` 驱动，无需额外准备驱动文件夹。
- **冲突自动清理**: 
    - 自动检测并卸载 IP 为 `10.30.56.230` 的旧版打印机。
    - 自动清理名称为 `武汉办-A4` 的冲突设备。
- **自动化配置**: 
    - 自动创建 TCP/IP 端口。
    - 自动安装并注册打印机驱动。
    - 自动添加打印机并重命名。
    - **自动禁用打印机共享**，提升安全性。
- **安装进度显示**: 实时展示每一个安装步骤及其进度。
- **测试页确认**: 安装完成后，可一键发送测试页以验证打印机是否正常工作。

## 使用说明
1. **运行环境**: Windows 10/11 系统。
2. **启动**: 双击运行 `dist/EPSON_C5790a_一键安装器.exe`。
3. **权限**: 程序启动时会请求管理员权限，请点击“是”以允许安装驱动。
4. **配置**: 
    - 默认 IP: `10.250.8.240`
    - 默认名称: `武汉办-A4`
    - 您可以根据需要修改上述信息。
5. **执行**: 点击“开始安装”，等待进度条完成。
6. **验证**: 安装成功后，根据提示选择是否打印测试页。

## 开发与打包
- **编程语言**: Python 3.13
- **GUI 框架**: Tkinter
- **逻辑引擎**: PowerShell
- **打包工具**: PyInstaller (One-File, UAC Admin)

## Builder & Support
- **Builder**: yingxiang.he
- **E-Mail**: [yingxiang.he@zkh.com](mailto:yingxiang.he@zkh.com)
- **Support**: 如安装失败，请通过企业微信联系 **IT小助手** 提交 IT 桌面工单。
