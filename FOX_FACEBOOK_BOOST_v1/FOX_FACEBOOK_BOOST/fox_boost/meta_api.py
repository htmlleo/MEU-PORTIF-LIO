import os
import requests
from dotenv import load_dotenv

load_dotenv()
BASE = "https://graph.facebook.com"

def get_page_info():
    version = os.getenv("META_GRAPH_VERSION", "v27.0")
    page_id = os.getenv("META_PAGE_ID", "").strip()
    token = os.getenv("META_PAGE_ACCESS_TOKEN", "").strip()
    if not page_id or not token:
        raise ValueError("Configure META_PAGE_ID e META_PAGE_ACCESS_TOKEN no arquivo .env.")
    url = f"{BASE}/{version}/{page_id}"
    response = requests.get(url, params={
        "fields": "id,name,followers_count",
        "access_token": token
    }, timeout=20)
    data = response.json()
    if response.status_code >= 400:
        raise RuntimeError(data.get("error", {}).get("message", response.text))
    return data

def get_page_insights():
    version = os.getenv("META_GRAPH_VERSION", "v27.0")
    page_id = os.getenv("META_PAGE_ID", "").strip()
    token = os.getenv("META_PAGE_ACCESS_TOKEN", "").strip()
    if not page_id or not token:
        raise ValueError("Configure META_PAGE_ID e META_PAGE_ACCESS_TOKEN no arquivo .env.")
    url = f"{BASE}/{version}/{page_id}/insights"
    params = {
        "metric": "page_media_view,page_post_engagements,page_daily_follows_unique",
        "period": "day",
        "access_token": token
    }
    response = requests.get(url, params=params, timeout=30)
    data = response.json()
    if response.status_code >= 400:
        raise RuntimeError(data.get("error", {}).get("message", response.text))
    return data
