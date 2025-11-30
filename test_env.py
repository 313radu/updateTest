import sys

print("Python executable:", sys.executable)

try:
    import requests
    print("Requests version:", requests.__version__)
    response = requests.get("https://httpbin.org/get")
    print("HTTP status code:", response.status_code)
except ImportError:
    print("requests is NOT installed in this environment.")
