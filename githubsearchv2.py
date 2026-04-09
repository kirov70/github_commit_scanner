import requests
import time
import json
import sys

# --- CONFIGURATION ---
# Replace with your actual GitHub Personal Access Token
GITHUB_TOKEN = "YOUR_GITHUB_PAT_HERE"

HEADERS = {
    "Authorization": f"Bearer {GITHUB_TOKEN}",
    "Accept": "application/vnd.github+json",
    "X-GitHub-Api-Version": "2022-11-28"
}

def search_github_commits(query):
    print(f"\n[*] Initiating OSINT scan for: {query}")
    print("[*] Queries to the GitHub Search API are rate-limited. Please wait...")
    print("-" * 60)

    base_url = "https://api.github.com/search/commits"

    params = {
        "q": query,
        "sort": "author-date",
        "order": "desc",
        "per_page": 30,
        "page": 1
    }

    total_findings = 0

    while True:
        try:
            response = requests.get(base_url, headers=HEADERS, params=params)

            # Handle Rate Limiting
            if response.status_code == 403:
                reset_time = int(response.headers.get('X-RateLimit-Reset', 0))
                sleep_time = max(reset_time - int(time.time()), 0) + 2
                print(f"[!] Rate limit hit. Cooling down for {sleep_time} seconds...")
                time.sleep(sleep_time)
                continue

            response.raise_for_status()
            data = response.json()

            items = data.get("items", [])
            if not items:
                break

            for item in items:
                total_findings += 1
                commit_sha = item.get("sha", "")[:8]
                repo_name = item.get("repository", {}).get("full_name", "Unknown Repo")
                html_url = item.get("html_url", "")

                commit_data = item.get("commit", {})
                author_name = commit_data.get("author", {}).get("name", "Unknown")
                author_email = commit_data.get("author", {}).get("email", "Unknown")
                date = commit_data.get("author", {}).get("date", "Unknown")
                message = commit_data.get("message", "").split('\n')[0]

                print(f"[+] Found:  {date}")
                print(f"    User:   {author_name} <{author_email}>")
                print(f"    Repo:   {repo_name}")
                print(f"    Commit: [{commit_sha}] {message}")
                print(f"    Link:   {html_url}")
                print("-" * 60)

            if 'next' not in response.links:
                break

            params['page'] += 1
            time.sleep(2) # Secondary rate limit prevention

        except requests.exceptions.RequestException as e:
            print(f"[-] API Error: {e}")
            break

    print(f"\n[*] Scan complete. Total hits: {total_findings}")

if __name__ == "__main__":
    # Ensure token is set
    if GITHUB_TOKEN == "YOUR_GITHUB_PAT_HERE" or not GITHUB_TOKEN:
        print("[-] Error: GITHUB_TOKEN is not set in the script.")
        sys.exit(1)

    # Prompt user for the target
    print("--- Tampa Technologies OSINT Tool ---")
    target = input("Enter the domain or email to search (e.g., @genesisda.com): ").strip()

    if not target:
        print("[-] Error: No target provided.")
        sys.exit(1)

    # Wrap in quotes to ensure exact string matching in GitHub's index
    search_github_commits(f'"{target}"')
