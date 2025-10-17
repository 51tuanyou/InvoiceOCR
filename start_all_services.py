#!/usr/bin/env python
"""
完整服务启动脚本 - 解决Flower问题
"""
import subprocess
import time
import sys
import os
import signal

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

def start_flower_simple():
    """启动Flower - 简化版本"""
    print("启动Flower监控...")
    # 使用最简单的Flower启动方式
    cmd = ['.venv\\Scripts\\pdm.exe', 'run', 'python', '-m', 'flower', 
           '-A', 'tasks.simple_test', '--port=5555']
    return subprocess.Popen(cmd, shell=True)

def check_services():
    """检查服务状态"""
    print("\n=== 检查服务状态 ===")
    
    # 检查Django
    try:
        import requests
        response = requests.get('http://localhost:8000/admin/', timeout=3)
        print(f"Django: 运行中 (状态码: {response.status_code})")
    except:
        print("Django: 未运行")
    
    # 检查Flower
    try:
        import requests
        response = requests.get('http://localhost:5555/', timeout=3)
        print(f"Flower: 运行中 (状态码: {response.status_code})")
    except:
        print("Flower: 未运行")
    
    # 检查Redis
    try:
        import redis
        r = redis.Redis(host='localhost', port=6379, db=0)
        r.ping()
        print("Redis: 运行中")
    except:
        print("Redis: 未运行")

def main():
    print("=== 启动所有服务 ===")
    
    processes = []
    
    try:
        # 启动Django
        django_proc = start_django()
        processes.append(('Django', django_proc))
        time.sleep(3)
        
        # 启动Celery
        celery_proc = start_celery()
        processes.append(('Celery', celery_proc))
        time.sleep(3)
        
        # 启动Flower
        flower_proc = start_flower_simple()
        processes.append(('Flower', flower_proc))
        time.sleep(5)
        
        # 检查服务状态
        check_services()
        
        print("\n=== 服务访问地址 ===")
        print("Django Admin: http://localhost:8000/admin/")
        print("Flower监控: http://localhost:5555/")
        print("\n按 Ctrl+C 停止所有服务")
        
        # 等待用户中断
        while True:
            time.sleep(1)
            
    except KeyboardInterrupt:
        print("\n正在停止所有服务...")
        for name, proc in processes:
            try:
                proc.terminate()
                print(f"{name} 已停止")
            except:
                pass
        print("所有服务已停止")

if __name__ == "__main__":
    main()
