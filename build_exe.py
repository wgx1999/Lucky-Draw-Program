"""
打包脚本：将抽奖程序打包为 Windows 可执行文件
"""

import subprocess
import sys
import os


def build():
    """使用 PyInstaller 打包程序"""
    
    print("🚀 开始打包大会抽奖程序...")
    print("=" * 50)
    
    # 检查 PyInstaller 是否安装
    try:
        import PyInstaller
        print("✅ PyInstaller 已安装")
    except ImportError:
        print("📦 安装 PyInstaller...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])
        print("✅ PyInstaller 安装完成")
    
    # 打包命令
    cmd = [
        "pyinstaller",
        "--onefile",           # 打包为单个文件
        "--windowed",          # Windows 应用程序（无控制台）
        "--name", "大会抽奖程序",  # 输出文件名
        "--clean",             # 清理临时文件
        "--noconfirm",         # 不确认覆盖
        "main.py"
    ]
    
    print("\n📦 执行打包命令...")
    print(" ".join(cmd))
    print("-" * 50)
    
    try:
        subprocess.check_call(cmd)
        print("\n" + "=" * 50)
        print("✅ 打包成功！")
        print(f"📁 可执行文件位置: {os.path.abspath('dist/大会抽奖程序.exe')}")
        print("\n💡 提示：")
        print("   - 将 .exe 文件和 sample_numbers.txt 一起复制到目标电脑")
        print("   - 在目标电脑上直接双击运行，无需安装 Python")
        print("=" * 50)
    except subprocess.CalledProcessError as e:
        print(f"\n❌ 打包失败: {e}")
        sys.exit(1)


if __name__ == "__main__":
    build()
