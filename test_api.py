import requests
import json

BASE_URL = 'http://127.0.0.1:5000/api'

def test_api():
    print("=" * 50)
    print("开始测试社区失物招领管理系统API")
    print("=" * 50)
    
    print("\n[测试1] 用户注册")
    register_data = {
        "username": "testuser",
        "email": "test@example.com",
        "password": "test123456"
    }
    response = requests.post(f'{BASE_URL}/auth/register', json=register_data)
    print(f"状态码: {response.status_code}")
    print(f"响应: {response.json()}")
    assert response.status_code in [201, 400], "注册失败"
    
    print("\n[测试2] 用户登录")
    login_data = {
        "username": "testuser",
        "password": "test123456"
    }
    response = requests.post(f'{BASE_URL}/auth/login', json=login_data)
    print(f"状态码: {response.status_code}")
    result = response.json()
    print(f"响应: {result}")
    assert response.status_code == 200, "登录失败"
    access_token = result['access_token']
    headers = {'Authorization': f'Bearer {access_token}'}
    
    print("\n[测试3] 创建分类")
    category_data = {
        "name": "证件",
        "description": "身份证、银行卡、学生证等证件类物品"
    }
    response = requests.post(f'{BASE_URL}/categories', json=category_data, headers=headers)
    print(f"状态码: {response.status_code}")
    result = response.json()
    print(f"响应: {result}")
    assert response.status_code in [201, 400], "创建分类失败"
    category_id = result.get('category', {}).get('id') if response.status_code == 201 else 1
    
    print("\n[测试4] 获取所有分类")
    response = requests.get(f'{BASE_URL}/categories')
    print(f"状态码: {response.status_code}")
    print(f"响应: {response.json()}")
    assert response.status_code == 200, "获取分类失败"
    
    print("\n[测试5] 发布失物信息")
    item_data = {
        "title": "在图书馆丢失黑色钱包",
        "description": "今天下午在图书馆二楼自习室丢失黑色钱包一个，内有身份证和银行卡",
        "item_type": "lost",
        "category_id": category_id,
        "location": "图书馆二楼自习室",
        "contact_info": "13800138000"
    }
    response = requests.post(f'{BASE_URL}/items', json=item_data, headers=headers)
    print(f"状态码: {response.status_code}")
    result = response.json()
    print(f"响应: {result}")
    assert response.status_code == 201, "发布失物信息失败"
    item_id = result['item']['id']
    
    print("\n[测试6] 获取失物列表（分页）")
    params = {'page': 1, 'per_page': 10}
    response = requests.get(f'{BASE_URL}/items', params=params)
    print(f"状态码: {response.status_code}")
    print(f"响应: {response.json()}")
    assert response.status_code == 200, "获取失物列表失败"
    
    print("\n[测试7] 关键词搜索")
    params = {'keyword': '钱包'}
    response = requests.get(f'{BASE_URL}/items', params=params)
    print(f"状态码: {response.status_code}")
    print(f"响应: {response.json()}")
    assert response.status_code == 200, "搜索失败"
    
    print("\n[测试8] 编辑失物信息")
    update_data = {
        "title": "在图书馆丢失黑色钱包（已找到）",
        "description": "今天下午在图书馆二楼自习室丢失黑色钱包一个，内有身份证和银行卡。已在服务台找回！"
    }
    response = requests.put(f'{BASE_URL}/items/{item_id}', json=update_data, headers=headers)
    print(f"状态码: {response.status_code}")
    print(f"响应: {response.json()}")
    assert response.status_code == 200, "编辑失物信息失败"
    
    print("\n[测试9] 获取个人发布的物品")
    response = requests.get(f'{BASE_URL}/items/my', headers=headers)
    print(f"状态码: {response.status_code}")
    print(f"响应: {response.json()}")
    assert response.status_code == 200, "获取个人物品失败"
    
    print("\n[测试10] 下架物品")
    response = requests.post(f'{BASE_URL}/items/{item_id}/offline', headers=headers)
    print(f"状态码: {response.status_code}")
    print(f"响应: {response.json()}")
    assert response.status_code == 200, "下架失败"
    
    print("\n" + "=" * 50)
    print("所有测试完成！")
    print("=" * 50)

if __name__ == '__main__':
    test_api()
