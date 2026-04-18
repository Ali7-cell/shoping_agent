import requests
import json

def test_chat():
    url = "http://localhost:8000/chat/"
    payload = {
        "session_id": "test_user_01",
        "message": "polo shirt under 10000"
    }
    headers = {
        "Content-Type": "application/json"
    }
    
    print(f"Testing POST {url}...")
    try:
        response = requests.post(url, json=payload, headers=headers, timeout=60)
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print("\nResponse Text:")
            print(data.get("response"))
            print("\nProducts Found:")
            for i, p in enumerate(data.get("products", []), 1):
                print(f"{i}. {p['name']} - Rs. {p['price']}")
        else:
            print(f"Error: {response.text}")
    except Exception as e:
        print(f"Request failed: {e}")

if __name__ == "__main__":
    test_chat()
