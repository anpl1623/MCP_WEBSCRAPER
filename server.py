import asyncio
import logging
import re
import requests
from bs4 import BeautifulSoup, Comment, NavigableString
from mcp.server import Server
from mcp.server.stdio import stdio_server
import mcp.types as types

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

server = Server("web-scraper")
UNWANTED_TAGS = ["script", "style", "noscript", "iframe", "svg", "header", "footer", "nav", "aside"]
UNWANTED_KEYWORDS_IN_ATTRIBUTES = ['sidebar', 'menu', 'navigation', 'ad-', 'ads', 'promo', 'cookie', 'popup', 'social']
BLOCK_ELEMENT_NAMES = ['p', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'li', 'div', 'br']


def clean_html(soup):
    """
    Removes unwanted tags and attributes from the BeautifulSoup object to isolate main content.
    """
    for tag_name in UNWANTED_TAGS:
        for element in soup.find_all(tag_name):
            element.decompose()

    for comment in soup.find_all(string=lambda text: isinstance(text, Comment)):
        comment.extract()


    for tag in soup.find_all(True):
        if tag.get('class'):
            classes = tag.get('class')
            if isinstance(classes, list):
                classes = ' '.join(classes)
            if any(keyword in classes.lower() for keyword in UNWANTED_KEYWORDS_IN_ATTRIBUTES):
                tag.decompose()
                continue
        if tag.get('id'):
            id_val = tag.get('id')
            if any(keyword in id_val.lower() for keyword in UNWANTED_KEYWORDS_IN_ATTRIBUTES):
                tag.decompose()
                continue

    return soup

def extract_main_content(soup) -> str:
    """
    Extracts the main textual content from a cleaned BeautifulSoup object.
    Prioritizes <main>, <article>, or falls back to the <body>.
    """

    content_root = soup.find('main') or soup.find('article') or soup.body
        
    if not content_root:
        return ""


    lines = []
    for element in content_root.descendants:
        if isinstance(element, NavigableString):
            text = str(element).strip()  # Convert NavigableString to string explicitly
            if text:
                lines.append(text)
        elif element.name in BLOCK_ELEMENT_NAMES:
             if lines and lines[-1] != '\n':
                 lines.append('\n')

    text_content = "".join(lines)
    text_content = re.sub(r'\n{3,}', '\n\n', text_content)
    
    return text_content.strip()

def perform_scrape(url: str) -> str:
    """
    Synchronously fetches a URL, cleans its HTML, and extracts the main text content.
    """
    try:
        headers = {
            'User-Agent': ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
                           '(KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36')
        }
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status() # Raise an HTTPError for bad responses (4xx or 5xx)
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        title = soup.title.string if soup.title else "No Title"
        
        cleaned_soup = clean_html(soup)
        text_content = extract_main_content(cleaned_soup)
        
        return f"Title: {title}\n\nContent:\n{text_content}"
        
    except requests.RequestException as e:
        logger.error(f"Request error while scraping {url}: {e}")
        return f"Error fetching URL: {e}"
    except Exception as e:
        logger.error(f"Unexpected error processing content from {url}: {e}")
        return f"Error processing content: {e}"

@server.list_tools()
async def handle_list_tools() -> list[types.Tool]:
    """
    Defines and lists the available tools for the MCP server.
    """
    return [
        types.Tool(
            name="scrape_url",
            description="Fetches a URL, extracts the main content (text), and returns it.",
            inputSchema={
                "type": "object",
                "properties": {
                    "url": {
                        "type": "string",
                        "description": "The URL to scrape."
                    }
                },
                "required": ["url"]
            }
        )
    ]

@server.call_tool()
async def handle_call_tool(
    name: str, arguments: dict | None
) -> list[types.TextContent | types.ImageContent | types.EmbeddedResource]:
    """
    Executes a tool call based on the provided name and arguments.
    """
    if name == "scrape_url":
        if not arguments or "url" not in arguments:
            raise ValueError("Missing 'url' argument for scrape_url tool.")
        
        url = arguments["url"]
        logger.info(f"Scraping URL: {url}")
        
        result = await asyncio.to_thread(perform_scrape, url)
        
        return [
            types.TextContent(
                type="text",
                text=result
            )
        ]
    
    raise ValueError(f"Unknown tool: {name}")

async def main():
    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            server.create_initialization_options()
        )

if __name__ == "__main__":
    asyncio.run(main())
