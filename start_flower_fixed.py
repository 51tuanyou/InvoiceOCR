#!/usr/bin/env python
"""
修复的Flower启动脚本
"""
import subprocess
import sys
import os
import time

def start_flower():
    """启动Flower监控 - 使用正确的参数"""
    print("启动Flower监控...")
    
    # 方法1: 使用celery命令启动flower
    try:
        cmd = [
            '.venv\\Scripts\\pdm.exe', 'run', 'python', '-m', 'celery',
            '-A', 'tasks.simple_test', 'flower',
            '--port=5555',
            '--address=0.0.0.0',
            '--basic_auth=admin:admin123'
        ]
        print(f"执行命令: {' '.join(cmd)}")
        process = subprocess.Popen(cmd, shell=True)
        return process
    except Exception as e:
        print(f"方法1失败: {e}")
        
        # 方法2: 直接使用flower命令
        try:
            cmd = [
                '.venv\\Scripts\\pdm.exe', 'run', 'python', '-m', 'flower',
                '-A', 'tasks.simple_test',
                '--port=5555',
                '--address=0.0.0.0'
            ]
            print(f"执行命令: {' '.join(cmd)}")
            process = subprocess.Popen(cmd, shell=True)
            return process
        except Exception as e2:
            print(f"方法2也失败: {e2}")
            return None

def main():
    print("=== 启动Flower监控 ===")
    
    # 启动Flower
    flower_proc = start_flower()
    
    if flower_proc:
        print("\nFlower监控已启动!")
        print("访问地址: http://localhost:5555/")
        print("用户名: admin, 密码: admin123")
        print("\n按 Ctrl+C 停止服务")
        
        try:
            # 等待用户中断
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n正在停止Flower...")
            flower_proc.terminate()
            print("Flower已停止")
    else:
        print("Flower启动失败!")

if __name__ == "__main__":
    main()
