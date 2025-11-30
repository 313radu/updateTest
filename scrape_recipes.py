import json
import time
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

BASE_URL = "https://www.recipetineats.com/category/collections/grilling-ideas-and-recipes/"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; recipe-scraper/1.0; +https://example.com/)"
}


def fetch(url: str) -> BeautifulSoup:
    resp = requests.get(url, headers=HEADERS, timeout=15)
    resp.raise_for_status()
    return BeautifulSoup(resp.text, "html.parser")


def get_recipe_links_from_category(category_url: str) -> set[str]:
    """Return a set of recipe URLs from one category page."""
    soup = fetch(category_url)

    # Try to limit to main content area
    main = soup.find("main") or soup
    links: set[str] = set()

    for a in main.find_all("a", href=True):
        href = a["href"]

        # Normalise relative URLs
        href = urljoin(category_url, href)

        # Keep only on-site recipe-like URLs, skip categories/pagination/anchors
        if not href.startswith("https://www.recipetineats.com/"):
            continue
        if "/category/" in href or "/page/" in href:
            continue
        if "#" in href:
            continue

        # Strip trailing slashes and query params for stable keys
        href = href.split("?", 1)[0].rstrip("/")
        links.add(href)

    return links


def extract_section_list(soup: BeautifulSoup, heading_text: str) -> list[str]:
    """
    Find a heading containing heading_text (e.g. 'Ingredients' or 'Instructions')
    and return the text of the first <ul>/<ol> list that follows it.
    """
    heading = soup.find(
        lambda tag: tag.name in ("h2", "h3", "h4")
        and heading_text.lower() in tag.get_text(strip=True).lower()
    )
    if not heading:
        return []

    list_tag = heading.find_next(lambda tag: tag.name in ("ul", "ol"))
    if not list_tag:
        return []

    items: list[str] = []
    for li in list_tag.find_all("li", recursive=True):
        text = li.get_text(" ", strip=True)
        if text:
            items.append(text)

    return items


def extract_image_url(soup: BeautifulSoup) -> str | None:
    """
    Try to extract the main recipe image URL.

    Priority:
    1) <meta property="og:image" content="...">
    2) <img class="wp-post-image" ...> (WordPress featured image)
    """
    # 1) Open Graph image
    og = soup.find("meta", property="og:image")
    if og and og.get("content"):
        return og.get("content").strip()

    # 2) WordPress featured image fallback
    img = soup.find("img", class_="wp-post-image")
    if img and img.get("src"):
        return img.get("src").strip()

    return None


def parse_recipe_page(url: str) -> dict:
    """Extract basic structured data from a recipe page."""
    soup = fetch(url)

    # Title – most recipe pages have the recipe name in the main <h1>
    title_tag = soup.find("h1")
    title = title_tag.get_text(strip=True) if title_tag else ""

    ingredients = extract_section_list(soup, "Ingredients")
    instructions = extract_section_list(soup, "Instructions")

    image_url = extract_image_url(soup)

    return {
        "url": url,
        "title": title,
        "image_url": image_url,
        "ingredients": ingredients,
        "instructions": instructions,
    }


def main():
    # Known pagination for this collection (pages 1–4)
    category_pages = [
        BASE_URL,
        f"{BASE_URL}page/2/",
        f"{BASE_URL}page/3/",
        f"{BASE_URL}page/4/",
    ]

    all_recipe_links: set[str] = set()

    # 1) Collect recipe links from all category pages
    for page_url in category_pages:
        print(f"[category] Fetching: {page_url}")
        try:
            links = get_recipe_links_from_category(page_url)
        except requests.RequestException as e:
            print(f"  ! Error fetching {page_url}: {e}")
            continue

        print(f"  -> Found {len(links)} candidate recipe links")
        all_recipe_links.update(links)
        time.sleep(1)  # be polite

    print(f"\nTotal unique recipe URLs: {len(all_recipe_links)}\n")

    # 2) Visit each recipe and extract data
    recipes: list[dict] = []
    for i, url in enumerate(sorted(all_recipe_links), start=1):
        print(f"[{i}/{len(all_recipe_links)}] Scraping recipe: {url}")
        try:
            data = parse_recipe_page(url)
            recipes.append(data)
        except requests.RequestException as e:
            print(f"  ! Error scraping {url}: {e}")
        time.sleep(1)

    # 3) Save to JSON file
    output_path = "recipes.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(recipes, f, ensure_ascii=False, indent=2)

    print(f"\nSaved {len(recipes)} recipes to {output_path}")


if __name__ == "__main__":
    main()
