#!/usr/bin/env python
"""
简化的服务启动脚本
"""
import subprocess
import time
import sys
import os

def start_django():
    """启动Django服务器"""
    print("启动Django服务器...")
    cmd = ['.venv\\Scripts\\pdm.exe', 'run', 'python', 'manage.py', 'runserver']
    return subprocess.Popen(cmd, shell=True)

def start_celery():
    """启动Celery Worker"""
    print("启动Celery Worker...")
    cmd = ['.venv\\Scripts\\pdm.exe', 'run', 'python', '-m', 'celery', 
           '-A', 'tasks.simple_test', 'worker', '--loglevel=info', '--concurrency=1']
    return subprocess.Popen(cmd, shell=True)

def start_flower():
    """启动Flower监控"""
    print("启动Flower监控...")
    cmd = ['.venv\\Scripts\\pdm.exe', 'run', 'python', '-m', 'flower', 
           '-A', 'tasks.simple_test', '--port=5555', '--address=0.0.0.0']
    return subprocess.Popen(cmd, shell=True)

def main():
    print("=== 启动所有服务 ===")
    
    # 启动Django
    django_proc = start_django()
    time.sleep(3)
    
    # 启动Celery
    celery_proc = start_celery()
    time.sleep(3)
    
    # 启动Flower
    flower_proc = start_flower()
    time.sleep(3)
    
    print("\n=== 服务状态 ===")
    print("Django Admin: http://localhost:8000/admin/")
    print("Flower监控: http://localhost:5555/")
    print("\n按 Ctrl+C 停止所有服务")
    
    try:
        # 等待用户中断
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n正在停止服务...")
        django_proc.terminate()
        celery_proc.terminate()
        flower_proc.terminate()
        print("所有服务已停止")

if __name__ == "__main__":
    main()
