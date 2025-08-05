#!/usr/bin/env python3
"""
语音会议助手启动脚本
提供多种启动选项和环境检查
"""

import os
import sys
import subprocess
import argparse
from pathlib import Path

def check_requirements():
    """检查必要的依赖是否已安装"""
    required_packages = [
        'streamlit',
        'whisper', 
        'openai',
        'librosa'
    ]
    
    missing_packages = []
    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print("❌ 缺少以下依赖包:")
        for package in missing_packages:
            print(f"   - {package}")
        print("\n🔧 请运行以下命令安装依赖:")
        print("   pip install -r requirements.txt")
        return False
    
    print("✅ 所有依赖包已安装")
    return True

def check_api_key():
    """检查OpenAI API密钥配置"""
    # 检查环境变量
    if os.getenv("OPENAI_API_KEY"):
        print("✅ 从环境变量读取到OpenAI API密钥")
        return True
    
    # 检查.env文件
    env_file = Path(".env")
    if env_file.exists():
        with open(env_file, 'r') as f:
            content = f.read()
            if "OPENAI_API_KEY=" in content and "your-openai-api-key-here" not in content:
                print("✅ 从.env文件读取到OpenAI API密钥")
                return True
    
    # 检查Streamlit secrets
    secrets_file = Path(".streamlit/secrets.toml")
    if secrets_file.exists():
        with open(secrets_file, 'r') as f:
            content = f.read()
            if "OPENAI_API_KEY" in content and "your-openai-api-key-here" not in content:
                print("✅ 从Streamlit secrets读取到OpenAI API密钥")
                return True
    
    print("⚠️  未找到OpenAI API密钥配置")
    print("📝 请按以下方式之一配置:")
    print("   1. 设置环境变量: export OPENAI_API_KEY='your-key'")
    print("   2. 复制.env.example为.env并填入密钥")
    print("   3. 编辑.streamlit/secrets.toml文件")
    return False

def run_streamlit(args):
    """启动Streamlit应用"""
    cmd = [
        "streamlit", "run", "src/main.py",
        "--server.port", str(args.port),
        "--server.address", args.host
    ]
    
    if args.dev:
        cmd.extend(["--server.runOnSave", "true"])
    
    if not args.browser:
        cmd.extend(["--server.headless", "true"])
    
    print(f"🚀 启动语音会议助手...")
    print(f"📍 访问地址: http://{args.host}:{args.port}")
    print("🛑 按 Ctrl+C 停止服务")
    
    try:
        subprocess.run(cmd)
    except KeyboardInterrupt:
        print("\n👋 服务已停止")

def setup_project():
    """项目初始化设置"""
    print("🔧 正在初始化项目...")
    
    # 创建必要的目录
    dirs = ["assets", "tests", "logs"]
    for dir_name in dirs:
        Path(dir_name).mkdir(exist_ok=True)
        print(f"✅ 创建目录: {dir_name}")
    
    # 复制配置文件
    if not Path(".env").exists() and Path(".env.example").exists():
        import shutil
        shutil.copy(".env.example", ".env")
        print("✅ 创建.env配置文件")
        print("📝 请编辑.env文件并填入你的OpenAI API密钥")
    
    print("🎉 项目初始化完成!")

def main():
    parser = argparse.ArgumentParser(description="语音会议助手启动器")
    parser.add_argument("--port", type=int, default=8501, help="服务端口 (默认: 8501)")
    parser.add_argument("--host", default="localhost", help="服务地址 (默认: localhost)")
    parser.add_argument("--dev", action="store_true", help="启用开发模式 (自动重载)")
    parser.add_argument("--no-browser", dest="browser", action="store_false", help="不自动打开浏览器")
    parser.add_argument("--setup", action="store_true", help="初始化项目设置")
    parser.add_argument("--check", action="store_true", help="仅检查环境配置")
    
    args = parser.parse_args()
    
    print("🎤 语音会议助手")
    print("=" * 50)
    
    if args.setup:
        setup_project()
        return
    
    # 环境检查
    if not check_requirements():
        sys.exit(1)
    
    api_key_ok = check_api_key()
    
    if args.check:
        if api_key_ok:
            print("\n✅ 环境配置正常，可以启动应用")
        else:
            print("\n❌ 环境配置有问题，请先配置API密钥")
        return
    
    if not api_key_ok:
        print("\n⚠️  API密钥未配置，应用可能无法正常工作")
        choice = input("是否继续启动? (y/N): ")
        if choice.lower() != 'y':
            print("👋 已取消启动")
            return
    
    # 启动应用
    run_streamlit(args)

if __name__ == "__main__":
    main()