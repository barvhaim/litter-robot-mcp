# Litter-Robot MCP Server 🤖

A [Model Context Protocol (MCP)](https://modelcontextprotocol.io) server that enables AI assistants like Claude to interact with Whisker Litter-Robot 4 devices. Query status, control devices, and retrieve activity data through natural language.

## Features

- 📊 **Status Monitoring** - Check litter levels, waste drawer status, and robot health
- 🔄 **Device Control** - Start cleaning cycles remotely
- 📜 **Activity History** - View recent robot activities and events
- 📈 **Usage Insights** - Get statistics and cycle history over time
- 🔌 **Real-time Ready** - Built on async architecture for future WebSocket support

## Quick Start

### Prerequisites

- Python 3.11 or higher
- [uv](https://github.com/astral-sh/uv) package manager
- Litter-Robot account with Litter-Robot 4 device

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd litter-robot-mcp
```

2. Install dependencies:
```bash
make install
# or: uv sync
```

3. Create `.env` file with your credentials:
```bash
cp .env.sample .env
# Edit .env and add your Litter-Robot credentials
```

```env
LITTER_ROBOT_EMAIL=your_email@example.com
LITTER_ROBOT_PASSWORD=your_password
```

4. Test the connection:
```bash
make test-connection
# or: uv run python test_connection.py
```

### Running the Server

#### Option 1: Standalone Mode
```bash
make run
# or: uv run python main.py
```

#### Option 2: MCP Inspector (for testing)
```bash
make inspector
# or: npx @modelcontextprotocol/inspector uv run python main.py
```

The inspector opens a web UI where you can test all MCP tools interactively.

#### Option 3: With Claude Desktop

Add to your Claude Desktop config file:

**macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`
**Windows**: `%APPDATA%\Claude\claude_desktop_config.json`

```json
{
  "mcpServers": {
    "litter-robot": {
      "command": "uv",
      "args": [
        "--directory",
        "/absolute/path/to/litter-robot-mcp",
        "run",
        "python",
        "main.py"
      ],
      "env": {
        "LITTER_ROBOT_EMAIL": "your_email@example.com",
        "LITTER_ROBOT_PASSWORD": "your_password"
      }
    }
  }
}
```

Then restart Claude Desktop and ask: *"What's the status of my litter robot?"*

## Available Tools

### `get_robots()`
List all Litter-Robot devices on your account with basic status information.

```
Found 1 robot(s):

🤖 Litter Box
   Serial: LR4-123456
   Model: Litter-Robot 4
   Status: Ready
   Online: True
   Litter Level: 85%
   Waste Drawer: 45%
```

### `get_robot_status(serial: str)`
Get detailed status for a specific robot including settings, power, and firmware info.

### `get_activity_history(serial: str, limit: int = 10)`
Retrieve recent activity history for a robot (cleaning cycles, detections, etc.).

### `get_insights(serial: str, days: int = 7)`
Get usage statistics and cycle history over a specified time period.

### `start_clean_cycle(serial: str)`
Manually trigger a cleaning cycle on the specified robot.

## Development

### Setup Development Environment

```bash
make dev
# or: uv sync --group dev
```

### Code Quality

```bash
# Format code
make format

# Lint code
make lint

# Format and lint together
make format lint
```

### Project Structure

```
litter-robot-mcp/
├── main.py                    # MCP server with tool implementations
├── test_connection.py         # Utility to test API credentials
├── start_cycle.py            # Quick script to start a cleaning cycle
├── pyproject.toml            # Project dependencies and config
├── Makefile                  # Common development commands
├── .env.sample               # Template for credentials
├── CLAUDE.md                 # Guidance for Claude Code
└── litter-robot-4-reference.md  # Complete API documentation
```

### Available Make Commands

```bash
make help            # Show available commands
make install         # Install dependencies
make dev             # Install dev dependencies
make run             # Run the MCP server
make inspector       # Run MCP Inspector for debugging
make test-connection # Test connection to Litter-Robot API
make format          # Format code with black
make lint            # Lint code with pylint
make test            # Run tests (not yet implemented)
make clean           # Remove venv and cache files
```

## Architecture

- **Framework**: [FastMCP](https://github.com/jlowin/fastmcp) - Lightweight MCP server framework
- **API Client**: [pylitterbot](https://github.com/natekspencer/pylitterbot) - Python async library for Litter-Robot API
- **Transport**: SSE (Server-Sent Events) for compatibility with Claude Desktop
- **Pattern**: Singleton Account connection reused across tool calls

### Tool Implementation Pattern

```python
@mcp.tool
async def tool_name(serial: str) -> str:
    """Tool description shown to AI"""
    try:
        account = await get_account()
        robot = get_robot_by_serial(account, serial)
        # Perform operation
        return formatted_result
    except Exception as e:
        return f"Error: {str(e)}"
```

## Future Enhancements

Potential tools to add (see `CLAUDE.md` for details):

- **Power Control**: `set_power()`, `reset_robot()`
- **Configuration**: `set_wait_time()`, `set_panel_lock()`, `set_name()`
- **Lighting**: `set_night_light_mode()`, `set_night_light_brightness()`, `set_panel_brightness()`
- **Real-time Updates**: WebSocket subscriptions for live status changes

## Troubleshooting

### Connection Issues

```bash
# Test your credentials
make test-connection
```

Common issues:
- Incorrect email/password in `.env`
- Network connectivity problems
- Litter-Robot API service unavailable

### MCP Server Not Found in Claude

1. Check the absolute path in `claude_desktop_config.json`
2. Verify `uv` is in your PATH
3. Restart Claude Desktop completely
4. Check Claude Desktop logs for errors

### Python Version

This project requires Python 3.11+. Check your version:
```bash
python --version
```

## Contributing

Contributions are welcome! Please:

1. Follow the existing code style (Black formatter, 100 char line length)
2. Run `make format lint` before committing
3. Add tests for new features (when test framework is added)
4. Update documentation as needed

## Code Style

- **Formatter**: Black (line length: 100)
- **Linter**: Pylint (minimum score: 7.0)
- **Type Hints**: Required for all function signatures
- **Docstrings**: Required for all MCP tools (becomes tool description)

## License

[Add your license here]

## Acknowledgments

- [pylitterbot](https://github.com/natekspencer/pylitterbot) - Excellent Python library for Litter-Robot API
- [FastMCP](https://github.com/jlowin/fastmcp) - Simple and powerful MCP server framework
- [Model Context Protocol](https://modelcontextprotocol.io) - Open standard for AI-app integration

## Resources

- [MCP Documentation](https://modelcontextprotocol.io/docs)
- [Litter-Robot Support](https://www.litter-robot.com/support)
- [pylitterbot GitHub](https://github.com/natekspencer/pylitterbot)
- Complete API reference: See `litter-robot-4-reference.md`

---

Built with ❤️ for cat owners who love automation
