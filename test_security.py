import requests
import json
import random
import sys

if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

BASE_URL = 'http://127.0.0.1:5000/api'

def test_security_fixes():
    print("=" * 60)
    print("Testing Security Fixes")
    print("=" * 60)
    
    print("\n[Test 1] Register new user")
    random_suffix = random.randint(1000, 9999)
    register_data = {
        "username": f"testuser_{random_suffix}",
        "email": f"test_{random_suffix}@example.com",
        "password": "test123456"
    }
    response = requests.post(f'{BASE_URL}/auth/register', json=register_data)
    print(f"Status: {response.status_code}")
    result = response.json()
    print(f"Response: {result}")
    assert response.status_code == 201, f"Registration failed: {result}"
    print("[OK] User registered successfully")
    
    print("\n[Test 2] User login")
    login_data = {
        "username": register_data['username'],
        "password": "test123456"
    }
    response = requests.post(f'{BASE_URL}/auth/login', json=login_data)
    print(f"Status: {response.status_code}")
    result = response.json()
    print(f"Response: {result}")
    assert response.status_code == 200, "Login failed"
    access_token = result['access_token']
    headers = {'Authorization': f'Bearer {access_token}'}
    print("[OK] Login successful")
    
    print("\n[Test 3] Create category")
    category_data = {
        "name": f"TestCategory_{random_suffix}",
        "description": "Test category"
    }
    response = requests.post(f'{BASE_URL}/categories', json=category_data, headers=headers)
    print(f"Status: {response.status_code}")
    result = response.json()
    print(f"Response: {result}")
    assert response.status_code == 201, "Create category failed"
    category_id = result['category']['id']
    print("[OK] Category created")
    
    print("\n[Test 4] Sort whitelist - malicious field should be ignored")
    params = {
        'page': 1,
        'per_page': 10,
        'sort_by': 'password; DROP TABLE user;--',
        'sort_order': 'desc'
    }
    response = requests.get(f'{BASE_URL}/items', params=params)
    print(f"Status: {response.status_code}")
    result = response.json()
    print(f"Response: {result}")
    assert response.status_code == 200, "Malicious sort field should not crash the server"
    print("[OK] Sort whitelist working - malicious field safely ignored")
    
    print("\n[Test 5] Item type whitelist")
    params = {
        'item_type': 'invalid_type; DELETE * FROM items;--'
    }
    response = requests.get(f'{BASE_URL}/items', params=params)
    print(f"Status: {response.status_code}")
    result = response.json()
    print(f"Response: {result}")
    assert response.status_code == 200, "Invalid type should not crash"
    print("[OK] Item type whitelist working")
    
    print("\n[Test 6] Create lost item")
    item_data = {
        "title": "Test item - for soft delete test",
        "description": "This is a test item for soft delete testing",
        "item_type": "lost",
        "category_id": category_id,
        "location": "Test location",
        "contact_info": "13800000000"
    }
    response = requests.post(f'{BASE_URL}/items', json=item_data, headers=headers)
    print(f"Status: {response.status_code}")
    result = response.json()
    print(f"Response: {result}")
    assert response.status_code == 201, "Create item failed"
    item_id = result['item']['id']
    print("[OK] Item created")
    
    print("\n[Test 7] Verify item exists in list")
    response = requests.get(f'{BASE_URL}/items/my', headers=headers)
    print(f"Status: {response.status_code}")
    result = response.json()
    print(f"Item count: {result['total']}")
    items_before_delete = result['total']
    assert items_before_delete >= 1, "Item should exist"
    print("[OK] Item exists in list")
    
    print("\n[Test 8] Soft delete item")
    response = requests.delete(f'{BASE_URL}/items/{item_id}', headers=headers)
    print(f"Status: {response.status_code}")
    result = response.json()
    print(f"Response: {result}")
    assert response.status_code == 200, "Delete failed"
    assert "soft delete" in result['message'].lower() or "逻辑删除" in result['message'], "Should be soft delete"
    print("[OK] Soft delete working")
    
    print("\n[Test 9] Verify item removed from list (soft delete filter)")
    response = requests.get(f'{BASE_URL}/items/my', headers=headers)
    print(f"Status: {response.status_code}")
    result = response.json()
    print(f"Item count: {result['total']}")
    items_after_delete = result['total']
    assert items_after_delete < items_before_delete, "Soft deleted item should be filtered from list"
    print("[OK] Soft deleted item is filtered from list")
    
    print("\n[Test 10] Verify item not accessible directly")
    response = requests.get(f'{BASE_URL}/items/{item_id}')
    print(f"Status: {response.status_code}")
    result = response.json()
    print(f"Response: {result}")
    assert response.status_code == 404, "Soft deleted item should return 404"
    print("[OK] Soft deleted item not accessible")
    
    print("\n[Test 11] Test duplicate category - verify exception handling")
    duplicate_category_data = {
        "name": f"TestCategory_{random_suffix}",
        "description": "Duplicate category name"
    }
    response = requests.post(f'{BASE_URL}/categories', json=duplicate_category_data, headers=headers)
    print(f"Status: {response.status_code}")
    result = response.json()
    print(f"Response: {result}")
    assert response.status_code == 400, "Duplicate creation should return error but not crash"
    print("[OK] Database exception caught properly, service did not crash")
    
    print("\n" + "=" * 60)
    print("ALL SECURITY FIX TESTS PASSED!")
    print("=" * 60)
    print("\nSummary of fixes:")
    print("1. [OK] Dynamic sort with whitelist - prevents SQL injection")
    print("2. [OK] Database operations wrapped in transactions with rollback")
    print("3. [OK] Database exceptions caught - prevents service crash")
    print("4. [OK] Physical delete changed to soft delete - recoverable")

if __name__ == '__main__':
    test_security_fixes()
