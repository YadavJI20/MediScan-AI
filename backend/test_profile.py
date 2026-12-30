import requests

login_url = "http://127.0.0.1:5000/login"
profile_url = "http://127.0.0.1:5000/profile"

login_data = {
    "email": "test@gmail.com",
    "password": "Test@123"
}

login_response = requests.post(login_url, json=login_data)

print("Login Status:", login_response.status_code)

login_result = login_response.json()

token = login_result["access_token"]

headers = {
    "Authorization": f"Bearer {token}"
}

profile_response = requests.get(
    profile_url,
    headers=headers
)

print("Profile Status:", profile_response.status_code)
print("Profile Response:", profile_response.text)