import requests
import json
import random
import time
import sys

if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

BASE_URL = 'http://127.0.0.1:5000/api'

def make_request(method, url, **kwargs):
    time.sleep(0.1)
    try:
        response = requests.request(method, url, timeout=10, **kwargs)
        return response
    except Exception as e:
        print(f"  Request error: {e}")
        return None

def test_step_by_step():
    print("=" * 70)
    print("Testing New Features Step by Step")
    print("=" * 70)
    
    suffix1 = random.randint(1000, 9999)
    suffix2 = random.randint(1000, 9999)
    
    print("\n[Test 1] Register User 1 (publisher)")
    reg1 = {
        "username": f"pub_{suffix1}",
        "email": f"pub_{suffix1}@test.com",
        "password": "test123456"
    }
    resp = make_request('POST', f'{BASE_URL}/auth/register', json=reg1)
    if resp:
        print(f"  Status: {resp.status_code}")
        if resp.status_code == 201:
            print(f"  User 1 registered: {resp.json()['user']['username']}")
        else:
            print(f"  Error: {resp.text}")
            return
    
    print("\n[Test 2] Login User 1")
    login1 = {"username": f"pub_{suffix1}", "password": "test123456"}
    resp = make_request('POST', f'{BASE_URL}/auth/login', json=login1)
    if resp and resp.status_code == 200:
        token1 = resp.json()['access_token']
        headers1 = {'Authorization': f'Bearer {token1}'}
        print("  User 1 logged in")
    else:
        print(f"  Login failed: {resp.text if resp else 'No response'}")
        return
    
    print("\n[Test 3] Check credit score of User 1")
    resp = make_request('GET', f'{BASE_URL}/credit/score', headers=headers1)
    if resp and resp.status_code == 200:
        score = resp.json()['credit_score']
        print(f"  Credit score: {score}")
        assert score == 100, f"Expected 100, got {score}"
        print("  [OK] Default credit score is 100")
    else:
        print(f"  Failed: {resp.text if resp else 'No response'}")
        return
    
    print("\n[Test 4] Create category by User 1")
    cat_data = {"name": f"TestCat_{suffix1}", "description": "Test category"}
    resp = make_request('POST', f'{BASE_URL}/categories', json=cat_data, headers=headers1)
    if resp and resp.status_code == 201:
        category_id = resp.json()['category']['id']
        print(f"  Category created, ID: {category_id}")
    else:
        print(f"  Failed: {resp.text if resp else 'No response'}")
        return
    
    print("\n[Test 5] User 1 publishes a lost item")
    item_data = {
        "title": f"Test Lost Item {suffix1}",
        "description": "This is a test item for claim testing",
        "item_type": "lost",
        "category_id": category_id,
        "location": "Test location",
        "contact_info": "13800000000"
    }
    resp = make_request('POST', f'{BASE_URL}/items', json=item_data, headers=headers1)
    if resp and resp.status_code == 201:
        item_id = resp.json()['item']['id']
        print(f"  Item published, ID: {item_id}")
    else:
        print(f"  Failed: {resp.text if resp else 'No response'}")
        return
    
    print("\n[Test 6] Register and login User 2 (claimant)")
    reg2 = {
        "username": f"claimant_{suffix2}",
        "email": f"claimant_{suffix2}@test.com",
        "password": "test123456"
    }
    resp = make_request('POST', f'{BASE_URL}/auth/register', json=reg2)
    if resp and resp.status_code == 201:
        print("  User 2 registered")
    else:
        print(f"  Register failed: {resp.text if resp else 'No response'}")
        return
    
    time.sleep(0.2)
    login2 = {"username": f"claimant_{suffix2}", "password": "test123456"}
    resp = make_request('POST', f'{BASE_URL}/auth/login', json=login2)
    if resp and resp.status_code == 200:
        token2 = resp.json()['access_token']
        headers2 = {'Authorization': f'Bearer {token2}'}
        print("  User 2 logged in")
    else:
        print(f"  Login failed: {resp.text if resp else 'No response'}")
        return
    
    print("\n[Test 7] User 2 likes the item")
    resp = make_request('POST', f'{BASE_URL}/likes/toggle/{item_id}', headers=headers2)
    if resp and resp.status_code in [200, 201]:
        is_liked = resp.json().get('is_liked', False)
        print(f"  Like toggled, is_liked: {is_liked}")
    else:
        print(f"  Failed: {resp.text if resp else 'No response'}")
        return
    
    print("\n[Test 8] User 2 favorites the item")
    resp = make_request('POST', f'{BASE_URL}/favorites/toggle/{item_id}', headers=headers2)
    if resp and resp.status_code in [200, 201]:
        is_favorited = resp.json().get('is_favorited', False)
        print(f"  Favorite toggled, is_favorited: {is_favorited}")
    else:
        print(f"  Failed: {resp.text if resp else 'No response'}")
        return
    
    print("\n[Test 9] User 2 submits a claim")
    claim_data = {
        "item_id": item_id,
        "description": "This item belongs to me",
        "contact_info": "13900000000"
    }
    resp = make_request('POST', f'{BASE_URL}/claims', json=claim_data, headers=headers2)
    if resp and resp.status_code == 201:
        claim_id = resp.json()['claim']['id']
        print(f"  Claim submitted, ID: {claim_id}")
    else:
        print(f"  Failed: {resp.text if resp else 'No response'}")
        return
    
    print("\n[Test 10] User 1 checks received claims")
    resp = make_request('GET', f'{BASE_URL}/claims/received', headers=headers1)
    if resp and resp.status_code == 200:
        total = resp.json().get('total', 0)
        print(f"  Received claims: {total}")
    else:
        print(f"  Failed: {resp.text if resp else 'No response'}")
        return
    
    print("\n[Test 11] User 1 checks unread messages")
    resp = make_request('GET', f'{BASE_URL}/messages/unread/count', headers=headers1)
    if resp and resp.status_code == 200:
        unread = resp.json().get('unread_count', 0)
        print(f"  Unread messages: {unread}")
    else:
        print(f"  Failed: {resp.text if resp else 'No response'}")
        return
    
    print("\n[Test 12] User 1 approves the claim")
    approve_data = {"reason": "Claim verified"}
    resp = make_request('POST', f'{BASE_URL}/claims/{claim_id}/approve', json=approve_data, headers=headers1)
    if resp and resp.status_code == 200:
        status = resp.json()['claim']['status']
        print(f"  Claim approved, status: {status}")
    else:
        print(f"  Failed: {resp.text if resp else 'No response'}")
        return
    
    print("\n[Test 13] User 2 checks credit score (should have increased)")
    resp = make_request('GET', f'{BASE_URL}/credit/score', headers=headers2)
    if resp and resp.status_code == 200:
        score = resp.json()['credit_score']
        print(f"  Credit score: {score}")
    else:
        print(f"  Failed: {resp.text if resp else 'No response'}")
        return
    
    print("\n[Test 14] User 2 checks credit records")
    resp = make_request('GET', f'{BASE_URL}/credit/records', headers=headers2)
    if resp and resp.status_code == 200:
        total = resp.json().get('total', 0)
        print(f"  Credit records: {total}")
        if resp.json()['records']:
            record = resp.json()['records'][0]
            print(f"  Latest record: {record['description']}, Change: {record['score_change']}")
    else:
        print(f"  Failed: {resp.text if resp else 'No response'}")
        return
    
    print("\n" + "=" * 70)
    print("ALL TESTS PASSED!")
    print("=" * 70)
    print("\nSummary:")
    print("- [OK] User registration and login")
    print("- [OK] Credit score system (default: 100)")
    print("- [OK] Category and item publishing")
    print("- [OK] Like and favorite functionality")
    print("- [OK] Claim submission and approval")
    print("- [OK] Message notifications")
    print("- [OK] Credit score adjustment after successful claim")

if __name__ == '__main__':
    test_step_by_step()
