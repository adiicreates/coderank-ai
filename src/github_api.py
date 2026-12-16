
import requests
import os

from dotenv import load_dotenv

load_dotenv()

BASE_URL = "https://api.github.com"


def get_headers():

    token = os.getenv("GITHUB_TOKEN")

    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28"
    }

    if token:
        headers["Authorization"] = f"Bearer {token}"

    return headers


def get_user(username):

    response = requests.get(
        f"{BASE_URL}/users/{username}",
        headers=get_headers(),
        timeout=15
    )

    if response.status_code == 404:
        raise ValueError("GitHub username not found.")

    response.raise_for_status()

    return response.json()


def get_repositories(username):

    response = requests.get(
        f"{BASE_URL}/users/{username}/repos",
        headers=get_headers(),
        params={
            "per_page": 100,
            "sort": "updated",
            "type": "owner"
        },
        timeout=20
    )

    response.raise_for_status()

    return response.json()


def get_commits(owner, repo):

    response = requests.get(
        f"{BASE_URL}/repos/{owner}/{repo}/commits",
        headers=get_headers(),
        params={"per_page": 100},
        timeout=20
    )

    # GitHub returns 409 for repositories with no commits
    if response.status_code == 409:
        return []

    response.raise_for_status()
    return response.json()


def check_readme(owner, repo):

    response = requests.get(
        f"{BASE_URL}/repos/{owner}/{repo}/readme",
        headers=get_headers(),
        timeout=15
    )

    if response.status_code == 404:
        return False

    response.raise_for_status()
    return True
