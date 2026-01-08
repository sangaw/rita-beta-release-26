# RITA Agentic AI - Beta Release 2026

Beta release repository for RITA Agentic AI project using Model Context Protocol (MCP).

## Project Structure

```
rita-beta-release-26/
├── src/                    # Source code package
│   ├── deployment/         # Deployment-related code
│   │   └── mcp/           # MCP server implementations
│   └── __init__.py
├── test/                   # Test package
│   └── __init__.py
├── config/                 # Configuration files
│   ├── local-settings.json.example  # Template for local settings
│   └── .gitkeep
├── logs/                   # Log files directory (gitignored)
│   └── .gitkeep
├── .gitignore             # Git ignore rules
└── README.md              # This file
```

## Setup

### Prerequisites

- Python 3.8 or higher
- pip

### Installation

1. Clone the repository:
```bash
git clone https://github.com/sangaw/rita-beta-release-26.git
cd rita-beta-release-26
```

2. Create a virtual environment:
```bash
python -m venv venv
```

3. Activate the virtual environment:
   - On Windows:
     ```bash
     venv\Scripts\activate
     ```
   - On macOS/Linux:
     ```bash
     source venv/bin/activate
     ```

4. Install dependencies:
```bash
pip install -r requirements.txt
```

5. Set up local configuration:
```bash
cp config/local-settings.json.example config/local-settings.json
```

Edit `config/local-settings.json` with your local credentials and settings. **This file is gitignored and will not be committed to the repository.**

## Configuration

### Local Settings

The `config/local-settings.json` file is used for local development and contains sensitive information like API keys and credentials. This file is excluded from version control.

To set up:
1. Copy `config/local-settings.json.example` to `config/local-settings.json`
2. Fill in your actual credentials and settings
3. Never commit `local-settings.json` to the repository

## MCP Servers

This project includes MCP (Model Context Protocol) server implementations in `src/deployment/mcp/`:

- `example_mcp_server.py` - Example MCP server with trading-related tools
- `mcp_trading_server.py` - Trading-specific MCP server
- `mcp-server.py` - Base MCP server implementation

## Running the Project

### Example MCP Server

```bash
python src/deployment/mcp/example_mcp_server.py
```

## Development

### Running Tests

```bash
pytest test/
```

### Code Style

Follow PEP 8 style guidelines for Python code.

## Security

- **Never commit sensitive information** to the repository
- All credentials should be stored in `config/local-settings.json`
- The `.gitignore` file is configured to exclude:
  - `local-settings.json`
  - Log files
  - Virtual environments
  - Credential files
  - Other sensitive data

## Contributing

1. Create a feature branch
2. Make your changes
3. Ensure tests pass
4. Submit a pull request

## License

MIT License - see LICENSE file for details

## Repository

Remote repository: https://github.com/sangaw/rita-beta-release-26.git
