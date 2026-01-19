print(">>> SCRAPER FILE LOADED <<<")

import requests
from bs4 import BeautifulSoup


class WikipediaScraperError(Exception):
    pass


HEADERS = {
    "User-Agent": "Mozilla/5.0 (Android 10; Mobile)",
    "Accept-Language": "en-US,en;q=0.9",
}


def extract_entities_and_topics(soup: BeautifulSoup) -> dict:
    people = set()
    organizations = set()
    locations = set()
    related_topics = set()

    # Internal Wikipedia links → related topics
    for a in soup.select("a[href^='/wiki/']"):
        title = a.get("title")
        href = a.get("href")

        if not title or ":" in href:
            continue

        related_topics.add(title)

    # Bold text heuristic → people/entities
    for bold in soup.find_all("b"):
        text = bold.get_text(strip=True)
        if 3 < len(text) < 60:
            people.add(text)

    return {
        "key_entities": {
            "people": list(people)[:5],
            "organizations": list(organizations),
            "locations": list(locations),
        },
        "related_topics": list(related_topics)[:10],
    }


def scrape_wikipedia(url: str) -> dict:
    if "wikipedia.org/wiki/" not in url:
        raise WikipediaScraperError("URL is not a valid Wikipedia article")

    # Force mobile Wikipedia (important for India)
    url = url.replace(
        "https://en.wikipedia.org/",
        "https://en.m.wikipedia.org/"
    )

    try:
        response = requests.get(url, headers=HEADERS, timeout=15)
        response.raise_for_status()
    except requests.exceptions.RequestException as e:
        raise WikipediaScraperError(f"Failed to fetch Wikipedia page: {e}")

    soup = BeautifulSoup(response.text, "html.parser")

    # Title
    title_tag = soup.find("h1")
    if not title_tag:
        raise WikipediaScraperError("Article title not found")

    title = title_tag.get_text(strip=True)

    # Main content
    content_div = soup.find("div", id="mw-content-text")
    if not content_div:
        raise WikipediaScraperError("Article content not found")

    paragraphs = []
    for p in content_div.find_all("p"):
        if p.find_parent("table"):
            continue

        text = p.get_text(strip=True)
        if len(text) < 40:
            continue

        paragraphs.append(text)

    if not paragraphs:
        raise WikipediaScraperError("No usable article content found")

    content_text = "\n".join(paragraphs[:12])[:4000]
    summary = paragraphs[0] if paragraphs else ""

    # Section headings
    sections = []
    for h in content_div.find_all("h2"):
        span = h.find("span", class_="mw-headline")
        if span:
            sections.append(span.get_text(strip=True))

    # Entities & topics
    entities = extract_entities_and_topics(soup)

    return {
        "url": url,
        "title": title,
        "summary": summary,
        "content": content_text,
        "sections": sections[:10],
        **entities,
    }