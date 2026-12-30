import requests


login_url = "http://127.0.0.1:5000/login"
process_url = "http://127.0.0.1:5000/process-document"


# Login
login_data = {
    "email": "test@gmail.com",
    "password": "Test@123"
}

login_response = requests.post(
    login_url,
    json=login_data
)

login_result = login_response.json()

token = login_result["access_token"]


# JWT Header
headers = {
    "Authorization": f"Bearer {token}"
}


# Document to process
data = {
    "filename": "sample.png"
}


response = requests.post(
    process_url,
    headers=headers,
    data=data
)


print("Status Code:", response.status_code)
print("Response:")
print(response.text)