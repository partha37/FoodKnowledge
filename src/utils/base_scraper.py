import requests
import time
import random
from bs4 import BeautifulSoup
import os

class BaseScraper:
    def __init__(self, headers=None):
        self.headers = headers or {
            'User-Agent': os.getenv('USER_AGENT', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)')
        }
        self.session = requests.Session()
        self.session.headers.update(self.headers)
        self.source_name = "base"
    
    def get_page(self, url, params=None):
        try:
            response = self.session.get(url, params=params, timeout=30)
            response.raise_for_status()
            return BeautifulSoup(response.content, 'lxml')
        except Exception as e:
            print(f"Error fetching {url}: {e}")
            return None
    
    def rate_limit(self, min_delay=1, max_delay=3):
        time.sleep(random.uniform(min_delay, max_delay))
    
    def extract_text(self, element, selector=None):
        if not element:
            return ""
        if selector:
            found = element.select_one(selector)
            return found.get_text(strip=True) if found else ""
        return element.get_text(strip=True)
    
    def extract_list(self, element, selector):
        if not element:
            return []
        items = element.select(selector)
        return [item.get_text(strip=True) for item in items if item.get_text(strip=True)]
