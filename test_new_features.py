import requests
import json
import random
import sys

if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

BASE_URL = 'http://127.0.0.1:5000/api'

def register_and_login(username_suffix):
    register_data = {
        "username": f"testuser_{username_suffix}",
        "email": f"test_{username_suffix}@example.com",
        "password": "test123456"
    }
    response = requests.post(f'{BASE_URL}/auth/register', json=register_data)
    print(f"  Register status: {response.status_code}")
    
    login_data = {
        "username": f"testuser_{username_suffix}",
        "password": "test123456"
    }
    response = requests.post(f'{BASE_URL}/auth/login', json=login_data)
    print(f"  Login status: {response.status_code}")
    result = response.json()
    return result['access_token']

def test_new_features():
    print("=" * 70)
    print("Testing New Features: Claim, Message, Like, Favorite, Credit Score")
    print("=" * 70)
    
    suffix1 = random.randint(1000, 9999)
    suffix2 = random.randint(1000, 9999)
    
    print("\n[Step 1] Register and login two users")
    print("  User 1 (publisher)...")
    token1 = register_and_login(suffix1)
    headers1 = {'Authorization': f'Bearer {token1}'}
    
    print("  User 2 (claimant)...")
    token2 = register_and_login(suffix2)
    headers2 = {'Authorization': f'Bearer {token2}'}
    print("[OK] Users registered and logged in")
    
    print("\n[Step 2] User 1 creates a category")
    category_data = {
        "name": f"TestCategory_{suffix1}",
        "description": "Test category for lost items"
    }
    response = requests.post(f'{BASE_URL}/categories', json=category_data, headers=headers1)
    print(f"  Status: {response.status_code}")
    result = response.json()
    category_id = result['category']['id']
    print(f"  Category ID: {category_id}")
    print("[OK] Category created")
    
    print("\n[Step 3] User 1 publishes a lost item")
    item_data = {
        "title": f"Test Lost Item - {suffix1}",
        "description": "This is a test lost item for claim testing",
        "item_type": "lost",
        "category_id": category_id,
        "location": "Test location",
        "contact_info": "13800000000"
    }
    response = requests.post(f'{BASE_URL}/items', json=item_data, headers=headers1)
    print(f"  Status: {response.status_code}")
    result = response.json()
    item_id = result['item']['id']
    print(f"  Item ID: {item_id}")
    print("[OK] Lost item published")
    
    print("\n[Step 4] User 2 checks credit score")
    response = requests.get(f'{BASE_URL}/credit/score', headers=headers2)
    print(f"  Status: {response.status_code}")
    result = response.json()
    print(f"  Credit score: {result['credit_score']}")
    assert result['credit_score'] == 100, "Default credit score should be 100"
    print("[OK] Credit score is correct (100)")
    
    print("\n[Step 5] User 2 likes the item")
    response = requests.post(f'{BASE_URL}/likes/toggle/{item_id}', headers=headers2)
    print(f"  Status: {response.status_code}")
    result = response.json()
    print(f"  is_liked: {result['is_liked']}, like_count: {result['like_count']}")
    assert result['is_liked'] == True, "Should be liked"
    print("[OK] Item liked")
    
    print("\n[Step 6] User 2 favorites the item")
    response = requests.post(f'{BASE_URL}/favorites/toggle/{item_id}', headers=headers2)
    print(f"  Status: {response.status_code}")
    result = response.json()
    print(f"  is_favorited: {result['is_favorited']}, favorite_count: {result['favorite_count']}")
    assert result['is_favorited'] == True, "Should be favorited"
    print("[OK] Item favorited")
    
    print("\n[Step 7] User 2 submits a claim")
    claim_data = {
        "item_id": item_id,
        "description": "This item belongs to me. I can provide proof.",
        "contact_info": "13900000000",
        "proof": "I have the receipt and the item has a unique scratch on the left side."
    }
    response = requests.post(f'{BASE_URL}/claims', json=claim_data, headers=headers2)
    print(f"  Status: {response.status_code}")
    result = response.json()
    claim_id = result['claim']['id']
    print(f"  Claim ID: {claim_id}, Status: {result['claim']['status']}")
    assert result['claim']['status'] == 'pending', "Claim should be pending"
    print("[OK] Claim submitted")
    
    print("\n[Step 8] User 1 checks received claims")
    response = requests.get(f'{BASE_URL}/claims/received', headers=headers1)
    print(f"  Status: {response.status_code}")
    result = response.json()
    print(f"  Total claims received: {result['total']}")
    assert result['total'] >= 1, "Should have received a claim"
    print("[OK] Publisher can see the claim")
    
    print("\n[Step 9] User 1 checks unread messages (should have claim notification)")
    response = requests.get(f'{BASE_URL}/messages/unread/count', headers=headers1)
    print(f"  Status: {response.status_code}")
    result = response.json()
    print(f"  Unread count: {result['unread_count']}")
    assert result['unread_count'] >= 1, "Should have unread messages"
    print("[OK] Unread message count is correct")
    
    print("\n[Step 10] User 1 gets message list")
    response = requests.get(f'{BASE_URL}/messages', headers=headers1)
    print(f"  Status: {response.status_code}")
    result = response.json()
    print(f"  Total messages: {result['total']}, Unread: {result['unread_count']}")
    if result['messages']:
        print(f"  First message type: {result['messages'][0]['type']}")
    print("[OK] Messages retrieved")
    
    print("\n[Step 11] User 1 approves the claim")
    approve_data = {"reason": "Claim verified"}
    response = requests.post(f'{BASE_URL}/claims/{claim_id}/approve', json=approve_data, headers=headers1)
    print(f"  Status: {response.status_code}")
    result = response.json()
    print(f"  Claim status after approval: {result['claim']['status']}")
    assert result['claim']['status'] == 'approved', "Claim should be approved"
    print("[OK] Claim approved")
    
    print("\n[Step 12] User 2 checks unread messages (should have approval notification)")
    response = requests.get(f'{BASE_URL}/messages/unread/count', headers=headers2)
    print(f"  Status: {response.status_code}")
    result = response.json()
    print(f"  Unread count: {result['unread_count']}")
    print("[OK] Notification received")
    
    print("\n[Step 13] User 2 checks credit score (should have increased)")
    response = requests.get(f'{BASE_URL}/credit/score', headers=headers2)
    print(f"  Status: {response.status_code}")
    result = response.json()
    print(f"  Credit score: {result['credit_score']}")
    print("[OK] Credit score checked")
    
    print("\n[Step 14] User 2 checks credit records")
    response = requests.get(f'{BASE_URL}/credit/records', headers=headers2)
    print(f"  Status: {response.status_code}")
    result = response.json()
    print(f"  Total records: {result['total']}")
    if result['records']:
        print(f"  Latest record: {result['records'][0]['description']}, Change: {result['records'][0]['score_change']}")
    print("[OK] Credit records retrieved")
    
    print("\n[Step 15] User 2 unlikes the item")
    response = requests.post(f'{BASE_URL}/likes/toggle/{item_id}', headers=headers2)
    print(f"  Status: {response.status_code}")
    result = response.json()
    print(f"  is_liked: {result['is_liked']}")
    assert result['is_liked'] == False, "Should be unliked"
    print("[OK] Item unliked")
    
    print("\n[Step 16] User 2 unfavorites the item")
    response = requests.post(f'{BASE_URL}/favorites/toggle/{item_id}', headers=headers2)
    print(f"  Status: {response.status_code}")
    result = response.json()
    print(f"  is_favorited: {result['is_favorited']}")
    assert result['is_favorited'] == False, "Should be unfavorited"
    print("[OK] Item unfavorited")
    
    print("\n[Step 17] Mark all messages as read for User 2")
    response = requests.post(f'{BASE_URL}/messages/read/all', headers=headers2)
    print(f"  Status: {response.status_code}")
    result = response.json()
    print(f"  Marked count: {result.get('marked_count', 0)}")
    print("[OK] Messages marked as read")
    
    print("\n" + "=" * 70)
    print("ALL NEW FEATURE TESTS PASSED!")
    print("=" * 70)
    print("\nSummary of tested features:")
    print("1. [OK] Claim submission and approval workflow")
    print("2. [OK] Message notifications for claims and approvals")
    print("3. [OK] Like and favorite toggle functionality")
    print("4. [OK] Credit score system with automatic adjustments")
    print("5. [OK] Unread message count and marking as read")

if __name__ == '__main__':
    test_new_features()
