import subprocess
import json
import sys

# Start the MCP server
proc = subprocess.Popen(
    ["/app/auto-mcp-upload/.venv/bin/python", "-m", "kreuzberg", "mcp"],
    stdin=subprocess.PIPE,
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE,
    text=True
)

# Send initialize request
init_request = {
    "jsonrpc": "2.0",
    "id": 1,
    "method": "initialize",
    "params": {
        "protocolVersion": "2024-11-05",
        "capabilities": {},
        "clientInfo": {"name": "test", "version": "1.0"}
    }
}

proc.stdin.write(json.dumps(init_request) + "\n")
proc.stdin.flush()

# Read response
response_line = proc.stdout.readline()
print("Initialize response:", response_line.strip())

# Send initialized notification
proc.stdin.write(json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}) + "\n")
proc.stdin.flush()

# Send tools/list request
tools_request = {
    "jsonrpc": "2.0",
    "id": 2,
    "method": "tools/list"
}

proc.stdin.write(json.dumps(tools_request) + "\n")
proc.stdin.flush()

# Read tools response
tools_response_line = proc.stdout.readline()
print("Tools response:", tools_response_line.strip())

# Terminate
proc.stdin.close()
proc.terminate()
proc.wait()

# Parse and display tools
if tools_response_line:
    try:
        response = json.loads(tools_response_line)
        if "result" in response and "tools" in response["result"]:
            tools = response["result"]["tools"]
            print(f"\nFound {len(tools)} tools:")
            for tool in tools:
                print(f"  - {tool['name']}: {tool.get('description', 'No description')}")
            sys.exit(0)
    except json.JSONDecodeError:
        pass

sys.exit(1)
