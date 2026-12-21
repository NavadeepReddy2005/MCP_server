# MCP Server and LangGraph Agents

A project exploring the Model Context Protocol (MCP) and LangGraph:

- a FastMCP server that exposes file tools
- a tool-calling agent that uses MCP tools from a local server and from GitHub
- building blocks for a planner, worker and synthesizer workflow

## Project structure

| File | Purpose |
|---|---|
| `server.py` | FastMCP server with file tools, limited to one workspace folder |
| `main.py` | LangGraph agent connected to MCP servers |
| `nodes.py` | Planner, work assigner, worker and synthesizer nodes |
| `state.py` | Pydantic models and graph state definitions |
| `requirements.txt` | Python dependencies |

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key
GITHUB_PERSONAL_ACCESS_TOKEN=your_github_token
```

## MCP file server

```bash
python server.py
```

The server communicates over stdio, so it is normally launched by an MCP client.

| Tool | Description |
|---|---|
| `Read_File(path)` | Read a UTF-8 text file |
| `Create_File(path)` | Create an empty file; fails if it already exists |
| `Write_File(path, content)` | Write content to a file, overwriting it |
| `Create_Directory(path)` | Create a directory, including parents |

The workspace is set by `WORKSPACE` in `server.py` (default `C:\MCP_server`). Paths outside it are rejected.

**Security note:** the default workspace contains `.env`, so a connected model can read or overwrite your API keys. Point `WORKSPACE` at a separate folder.

## Agent

```bash
python main.py
```

The agent uses `openai/gpt-oss-120b` on Groq and loops between the model and its tools until no more tool calls are needed. It connects to:

- **demo**: a local stdio server
- **github**: GitHub's hosted MCP server (`repos` and `issues` toolsets)

The `demo` entry currently points to `C:\Langgraph\mcp_server.py`, not this project's `server.py`. To use this project, set:

```python
"command": r"C:\MCP_server\.venv\Scripts\python.exe",
"args": [r"C:\MCP_server\server.py"],
```

The prompt sent by `main.py` is hard-coded as `list out the available tools`.

## Planner and worker workflow (work in progress)

`nodes.py` is intended to work like this:

1. **Planner** splits a task into 5-7 subtasks.
2. **WorkAssigner** sends each subtask to a parallel worker.
3. **Worker** completes its subtask.
4. **Synthesizer** combines the results.

No file builds or runs this graph yet.

## Known issues

- `WorkAssigner` loops over the `SubTasks` object. It should loop over `state['sub_tasks'].tasks`.
- `Worker` returns a string for `results`, but the reducer expects a list. It should return `{'results': [results]}`.
- `Synthesizer` receives only the results, not the original task.
- The system prompt in `main.py` says `create_file` and `write_file`, while `server.py` names them `Create_File` and `Write_File`.
