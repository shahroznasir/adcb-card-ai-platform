import sys
import os
import asyncio
from contextlib import AsyncExitStack
from typing import Dict, Any, Optional
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
class ADCBMCPClient:
    """
    An asynchronous client to interact with the ADCB Card FastMCP server.
    It spawns the server as a subprocess via standard input/output streams.
    """
    def __init__(self, server_path: Optional[str] = None):
        if not server_path:
            # Automatically resolve server path relative to this script
            current_dir = os.path.dirname(os.path.abspath(__file__))
            server_path = os.path.normpath(
                os.path.join(current_dir, "..", "..", "mcp-server", "app", "server.py")
            )
        self.server_path = os.path.abspath(server_path)
        self.exit_stack = AsyncExitStack()
        self.session: Optional[ClientSession] = None
    async def connect(self):
        """Spawns the FastMCP server process via stdio and initializes the session."""
        if not os.path.exists(self.server_path):
            raise FileNotFoundError(f"MCP Server script not found at: {self.server_path}")
        server_root = os.path.dirname(os.path.dirname(self.server_path))
        env = {**os.environ, "PYTHONPATH": server_root}
        server_params = StdioServerParameters(
            command=sys.executable,
            args=[self.server_path],
            env=env
        )
        stdio_transport = await self.exit_stack.enter_async_context(stdio_client(server_params))
        read_stream, write_stream = stdio_transport
        self.session = await self.exit_stack.enter_async_context(
            ClientSession(read_stream, write_stream)
        )
        await self.session.initialize()
    async def disconnect(self):
        """Gracefully shuts down the session and terminates the server process."""
        await self.exit_stack.aclose()
        self.session = None
    async def call_tool(self, tool_name: str, arguments: Optional[Dict[str, Any]] = None) -> Any:
        """
        Invokes a tool on the MCP server and returns the raw CallToolResult.
        """
        if not self.session:
            raise RuntimeError("Client is not connected. Call connect() first.")
        
        if arguments is None:
            arguments = {}
            
        result = await self.session.call_tool(tool_name, arguments)
        return result
async def main():
    """Simple verification test to run the client independently."""
    client = ADCBMCPClient()
    try:
        await client.connect()
        print("\n=== MCP CLIENT INDEPENDENT TEST ===")
        print("\n1. Testing list_card_categories:")
        categories = await client.call_tool("list_card_categories")
        print(categories)
        print("\n2. Testing get_cards_by_type (debit):")
        debit_cards = await client.call_tool("get_cards_by_type", {"card_type": "debit"})
        print(debit_cards)
        print("\n3. Testing search_cards (credit, travel):")
        travel_cards = await client.call_tool("search_cards", {"card_type": "credit", "category": "travel"})
        print(travel_cards)
        print("\n4. Testing get_card_details (credit-traveller):")
        details = await client.call_tool("get_card_details", {"card_id": "credit-traveller"})
        print(details)
    except Exception as e:
        print(f"Error during test: {e}")
    finally:
        await client.disconnect()
        print("\nDisconnected.")

if __name__ == "__main__":
    # Configure asyncio policy for Windows if needed, then run
    if sys.platform == 'win32':
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
    asyncio.run(main())
