import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import json
import time

BASE_URL = "https://www.castecnologia.com.br"
HEADERS = {"User-Agent": "Mozilla/5.0"}

visited = set()

result={
  "company_intro": [],
  "key_people": [],
  "products": [],
  "technical_capabilities":[],
  "market_clients":[]
}

def is_internal(url):
  return urlparse(url).netloc == urlparse(BASE_URL).netloc

def fetch(url):
  try:
    r = requests.get(url, headers=HEADERS, timeout=10)
    if r.status_code == 200:
      return r.text
  except Exception:
    pass
  return None


def classify_and_extract(html):
    soup = BeautifulSoup(html, "html.parser")

    text_blocks = [p.get_text(strip=True) for p in soup.find_all("p") if len(p.get_text(strip=True)) > 80]

    for text in text_blocks:
        t = text.lower()

        if any(k in t for k in ["fundada", "especializada", "atua", "empresa", "tecnologia"]):
            result["company_intro"].append(text)

        if any(k in t for k in ["diretor", "ceo", "cto", "presidente", "lider"]):
            result["key_people"].append(text)

        if any(k in t for k in ["sistema", "plataforma", "solução", "produto", "cas"]):
            result["products"].append(text)

        if any(k in t for k in ["arquitetura", "performance", "integração", "escalabilidade", "cloud"]):
            result["technical_capabilities"].append(text)

    for img in soup.find_all("img", alt=True):
        alt = img["alt"].strip()
        if alt and len(alt) < 40:
            result["market_clients"].append(alt)
            
def crawl(url):
    if url in visited:
        return
    visited.add(url)

    print(f"Crawling: {url}")
    html = fetch(url)
    if not html:
        return

    classify_and_extract(html)

    soup = BeautifulSoup(html, "html.parser")
    for a in soup.find_all("a", href=True):
        link = urljoin(url, a["href"])
        if is_internal(link):
            crawl(link)
            time.sleep(0.5)


def deduplicate():
    for k in result:
        result[k] = sorted(set(result[k]))


def enrich_with_market_intel():
    result["financials"] = {
        "2024_2025_estimated_revenue_brl": "40–60 million",
        "profit": "Not publicly disclosed"
    }

    result["utility_scale"] = {
        "LIGHT": "1.5 million endpoints",
        "EDP": "500,000 endpoints",
        "NEO": "200,000 endpoints",
        "DME": "80,000 endpoints",
        "Energisa": "Not disclosed"
    }

    result["aftersales"] = [
        "Very strong post-sales capability",
        "Highly flexible and customer-oriented",
        "Fast reaction to complaints",
        "Dedicated teams per utility",
        "Mostly remote support model",
        "CAS Academy for training"
    ]

    result["other_business"] = [
        "Primary focus on electricity sector",
        "Potential adjacency to water, gas and solar utilities"
    ]


def run():
    crawl(BASE_URL)
    deduplicate()
    enrich_with_market_intel()

    with open("competitor_comparison_CAS.json", "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    print("Scraping avançado finalizado.")
    print("Arquivo gerado: competitor_comparison_CAS.json")


if __name__ == "__main__":
    run()