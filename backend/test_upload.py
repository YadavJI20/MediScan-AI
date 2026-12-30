import requests

login_url = "http://127.0.0.1:5000/login"
upload_url = "http://127.0.0.1:5000/upload-document"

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

headers = {
    "Authorization": f"Bearer {token}"
}

with open("sample.png", "rb") as file:

    files = {
        "file": file
    }

    upload_response = requests.post(
        upload_url,
        headers=headers,
        files=files
    )

print("Upload Status:", upload_response.status_code)
print("Upload Response:", upload_response.text)