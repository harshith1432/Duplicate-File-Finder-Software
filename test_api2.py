import requests

url = "http://localhost:5000/api/scan/start"
payload = {
    "paths": ["d:/projects softwares/100 DAYS PROGRAM/Duplicate File Finder Software/duplicate-file-manager/dummy_test_folder"]
}
try:
    response = requests.post(url, json=payload)
    print("Status Code:", response.status_code)
    try:
        print("Response JSON:", response.json())
    except Exception as je:
        print("Response Text:", response.text)
except Exception as e:
    print(f"Error: {e}")
