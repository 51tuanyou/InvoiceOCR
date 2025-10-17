#!/usr/bin/env python
"""
测试Flower访问的脚本
"""
import requests
import time

def test_flower():
    """测试Flower访问"""
    urls = [
        'http://localhost:5555/',
        'http://localhost:5555/flower',
        'http://localhost:5555/tasks',
        'http://localhost:5555/workers'
    ]
    
    auth_options = [
        None,  # 无认证
        ('admin', 'admin123'),  # 基本认证
        ('admin', '123456'),  # 备用密码
    ]
    
    print("=== 测试Flower访问 ===")
    
    for url in urls:
        print(f"\n测试URL: {url}")
        
        for auth in auth_options:
            try:
                if auth:
                    response = requests.get(url, auth=auth, timeout=5)
                    print(f"  认证 {auth}: 状态码 {response.status_code}")
                    if response.status_code == 200:
                        print(f"  ✅ 成功访问! 内容长度: {len(response.text)}")
                        if 'Flower' in response.text or 'Celery' in response.text:
                            print(f"  ✅ 找到Flower内容!")
                            return True
                else:
                    response = requests.get(url, timeout=5)
                    print(f"  无认证: 状态码 {response.status_code}")
                    if response.status_code == 200:
                        print(f"  ✅ 成功访问! 内容长度: {len(response.text)}")
                        if 'Flower' in response.text or 'Celery' in response.text:
                            print(f"  ✅ 找到Flower内容!")
                            return True
            except Exception as e:
                print(f"  认证 {auth}: 错误 - {e}")
    
    print("\n❌ 所有访问方式都失败")
    return False

if __name__ == "__main__":
    test_flower()
