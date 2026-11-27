import requests
import re

url = "https://www.bing.com/search?q=NVIDIA+RTX"

headers = {
    "User-Agent": "Mozilla/5.0"
}

response = requests.get(
    url,
    headers=headers,
    timeout=20
)

print("Status:", response.status_code)
print("HTML length:", len(response.text))

match = re.search(
    r'<li[^>]*class="[^"]*b_algo[^"]*"[^>]*>(.*?)</li>',
    response.text,
    re.DOTALL | re.IGNORECASE
)

if match:

    print("\nRESULT BLOCK FOUND:\n")

    print(
        match.group(1)[:5000]
    )

else:

    print(
        "\nNO RESULT BLOCK FOUND"
    )