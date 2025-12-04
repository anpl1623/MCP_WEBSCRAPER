# MCP Web Scraper

This is a MCP server that provides a tool to scrape web pages and extract their main content.

## Features

- **`scrape_url`**: Fetches a URL, removes clutter (ads, navigation, etc.), and returns the clean text content.

## Installation

1.  **Clone the repository** or navigate to the directory.
2.  **Create a virtual environment**:
    ```bash
    python3 -m venv .venv
    source .venv/bin/activate
    ```
3.  **Install dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

## Usage with MCP Desktop

To use this server with MCP Desktop, add the following to your `mcp_desktop_config.json`:

```json
{
  "mcpServers": {
    "web-scraper": {
      "command": "/absolute/path/to/your/venv/bin/python",
      "args": [
        "/absolute/path/to/your/server.py"
      ]
    }
  }
}
```

**Important**: Replace `/absolute/path/to/your/...` with the actual absolute paths on your system.

## Development

To run the server manually (it uses stdio transport):

```bash
python server.py
```

