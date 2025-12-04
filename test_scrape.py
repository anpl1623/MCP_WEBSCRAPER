import requests
from bs4 import BeautifulSoup, Comment, NavigableString
import re

def clean_html(soup):
    for script in soup(["script", "style", "noscript", "iframe", "svg", "header", "footer", "nav", "aside"]):
        script.decompose()

    for comment in soup.find_all(string=lambda text: isinstance(text, Comment)):
        comment.extract()
        
    unwanted_keywords = ['sidebar', 'menu', 'navigation', 'ad-', 'ads', 'promo', 'cookie', 'popup', 'social']
    for tag in soup.find_all(True):
        if tag.get('class'):
            classes = tag.get('class')
            if isinstance(classes, list):
                classes = ' '.join(classes)
            if any(keyword in classes.lower() for keyword in unwanted_keywords):
                tag.decompose()
                continue
        if tag.get('id'):
            id_val = tag.get('id')
            if any(keyword in id_val.lower() for keyword in unwanted_keywords):
                tag.decompose()
                continue
    return soup

def extract_main_content(soup):
    content_root = soup.find('main')
    if not content_root:
        content_root = soup.find('article')
    if not content_root:
        content_root = soup.body
    if not content_root:
        return ""

    lines = []
    for element in content_root.descendants:
        if isinstance(element, NavigableString):
            text = element.strip()
            if text:
                lines.append(text)
        elif element.name in ['p', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'li', 'div', 'br']:
             if lines and lines[-1] != '\n':
                 lines.append('\n')

    text_content = "".join(lines)
    text_content = re.sub(r'\n{3,}', '\n\n', text_content)
    return text_content.strip()

def test_scrape(url):
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        print(f"Fetching {url}...")
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        print("Parsing...")
        soup = BeautifulSoup(response.text, 'html.parser')
        title = soup.title.string if soup.title else "No Title"
        
        cleaned_soup = clean_html(soup)
        text_content = extract_main_content(cleaned_soup)
        
        print(f"Title: {title}")
        print(f"Content length: {len(text_content)}")
        print("First 200 chars:")
        print(text_content[:200])
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_scrape("https://example.com")
