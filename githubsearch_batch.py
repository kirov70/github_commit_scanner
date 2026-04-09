import requests
import time
import csv
import sys
import os

# --- CONFIGURATION ---
# Replace with your actual GitHub Personal Access Token
GITHUB_TOKEN = "YOUR_GITHUB_PAT_HERE"

HEADERS = {
    "Authorization": f"Bearer {GITHUB_TOKEN}",
    "Accept": "application/vnd.github+json",
    "X-GitHub-Api-Version": "2022-11-28"
}

def search_github_commits(query):
    print(f"[*] Querying: {query}...", end="\r")

    base_url = "https://api.github.com/search/commits"
    params = {
        "q": f'"{query}"',
        "sort": "author-date",
        "order": "desc",
        "per_page": 5
    }

    try:
        response = requests.get(base_url, headers=HEADERS, params=params)

        # Handle Rate Limiting
        if response.status_code == 403:
            reset_time = int(response.headers.get('X-RateLimit-Reset', 0))
            sleep_time = max(reset_time - int(time.time()), 0) + 2
            print(f"\n[!] Rate limit hit. Cooling down for {sleep_time}s...")
            time.sleep(sleep_time)
            response = requests.get(base_url, headers=HEADERS, params=params)

        response.raise_for_status()
        data = response.json()
        items = data.get("items", [])

        if items:
            print(f"\n[+] FOUND {len(items)} hits for {query}:")
            for item in items:
                repo = item.get("repository", {}).get("full_name")
                url = item.get("html_url")
                print(f"    - {repo} | {url}")
            return len(items)
        return 0

    except Exception as e:
        print(f"\n[-] Error scanning {query}: {e}")
        return 0

def main():
    if GITHUB_TOKEN == "YOUR_GITHUB_PAT_HERE":
        print("[-] Error: Please update the GITHUB_TOKEN variable.")
        return

    print("--- Tampa Technologies Batch OSINT Scanner ---")
    file_path = input("Enter the path to your target file (CSV or TXT): ").strip()

    if not os.path.exists(file_path):
        print(f"[-] Error: File not found at {file_path}")
        return

    targets = []

    # Logic to handle both CSV and TXT inputs
    if file_path.lower().endswith('.csv'):
        with open(file_path, mode='r', encoding='utf-8-sig') as f:
            reader = csv.DictReader(f)
            for row in reader:
                # Prioritize 'email' column, fallback to 'Email'
                email = row.get('email') or row.get('Email')
                if email:
                    targets.append(email.strip())
    else:
        with open(file_path, mode='r', encoding='utf-8') as f:
            targets = [line.strip() for line in f if line.strip()]

    print(f"[*] Loaded {len(targets)} targets. Starting scan...\n")

    summary = []
    for target in targets:
        count = search_github_commits(target)
        if count > 0:
            summary.append(f"{target}: {count} hits")
        # 3-second delay to stay under Search API rate limits
        time.sleep(3)

    print("\n" + "="*40)
    print("SCAN COMPLETE")
    print("="*40)
    if summary:
        for line in summary:
            print(line)
    else:
        print("No public commit exposure found for the provided list.")

if __name__ == "__main__":
    main()
