"""Check: does limiting --tools (which drops ToolSearch) load every MCP tool schema up front?"""
import load
load.STEPS = [
    ("tools limited", ["--tools", "Write,Read,Edit"]),
    ("tools limited, no MCP", ["--tools", "Write,Read,Edit", "--strict-mcp-config"]),
]
load.main()
