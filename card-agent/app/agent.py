import sys
import os
import asyncio
from typing import List

from google import genai
from google.genai import types
from dotenv import load_dotenv

current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)
from prompts import SYSTEM_PROMPT
from mcp_client import ADCBMCPClient
load_dotenv()
list_card_categories_tool = types.FunctionDeclaration(
    name="list_card_categories",
    description="List all unique card categories available on the server.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={},
    )
)
get_cards_by_type_tool = types.FunctionDeclaration(
    name="get_cards_by_type",
    description="Get cards filtered by card type: 'credit' or 'debit'.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "card_type": types.Schema(
                type=types.Type.STRING,
                description="The type of card: 'credit' or 'debit'.",
                enum=["credit", "debit"]
            )
        },
        required=["card_type"]
    )
)
search_cards_tool = types.FunctionDeclaration(
    name="search_cards",
    description="Search cards by card type ('credit' or 'debit') and/or category (e.g. 'travel', 'cashback', 'rewards').",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "card_type": types.Schema(
                type=types.Type.STRING,
                description="The type of card: 'credit' or 'debit'.",
                enum=["credit", "debit"]
            ),
            "category": types.Schema(
                type=types.Type.STRING,
                description="The category of the card: 'travel', 'cashback', or 'rewards'.",
            )
        }
    )
)
get_card_details_tool = types.FunctionDeclaration(
    name="get_card_details",
    description="Get the full details of a card including all benefits by its ID.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "card_id": types.Schema(
                type=types.Type.STRING,
                description="The unique ID of the card (e.g. 'credit-traveller')."
            )
        },
        required=["card_id"]
    )
)
tools = [types.Tool(function_declarations=[
    list_card_categories_tool,
    get_cards_by_type_tool,
    search_cards_tool,
    get_card_details_tool
])]
async def run_agent_turn(
    client: genai.Client,
    history: List[types.Content],
    user_message: str,
    mcp_client: ADCBMCPClient
) -> str:
    """
    Executes a single turn of conversation with the Gemini agent.
    Maintains a list of conversation history, handles function calling loops,
    and returns the final text response.
    """
    history.append(types.Content(role="user", parts=[types.Part.from_text(text=user_message)]))
    max_loops = 5
    loop_count = 0
    while loop_count < max_loops:
        loop_count += 1
        config = types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            tools=tools,
            temperature=0.0 # Clear deterministic answers for tools and evaluation
        )
        max_retries = 7
        backoff = 2
        response = None
        for attempt in range(max_retries):
            try:
                response = await asyncio.wait_for(
                    asyncio.to_thread(
                        client.models.generate_content,
                        model='gemini-3.1-flash-lite',
                        contents=history,
                        config=config
                    ),
                    timeout=30
                )
                break
            except Exception as e:
                is_timeout = isinstance(e, asyncio.TimeoutError)
                if is_timeout or any(x in str(e) for x in ["429", "503", "RESOURCE_EXHAUSTED", "UNAVAILABLE"]):
                    sleep_time = (backoff ** attempt) + 15
                    reason = "Timeout" if is_timeout else "Rate limit / service unavailable"
                    print(f"  [Agent] {reason} hit. Retrying in {sleep_time}s...")
                    await asyncio.sleep(sleep_time)
                else:
                    raise e
        else:
            raise RuntimeError("Rate limit exceeded and retries failed.")
        if response.function_calls:
            history.append(response.candidates[0].content)
            tool_responses = []
            for function_call in response.function_calls:
                tool_name = function_call.name
                tool_args = function_call.args
                print(f"  [Agent CLI] Model requesting tool: {tool_name}({tool_args})")
                try:
                    tool_result = await mcp_client.call_tool(tool_name, tool_args)
                    text_content = ""
                    if hasattr(tool_result, 'content'):
                        for item in tool_result.content:
                            if hasattr(item, 'text'):
                                text_content += item.text
                            elif isinstance(item, dict) and 'text' in item:
                                text_content += item['text']
                            else:
                                text_content += str(item)
                    else:
                        text_content = str(tool_result)
                except Exception as e:
                    text_content = f"Error executing tool {tool_name}: {str(e)}"
                    print(f"  [Agent CLI] Tool error: {text_content}")
                part = types.Part.from_function_response(
                    name=tool_name,
                    response={'result': text_content}
                )
                tool_responses.append(part)
            history.append(types.Content(role="tool", parts=tool_responses))
            continue
        else:
            history.append(response.candidates[0].content)
            return response.text
    return "Error: Maximum tool loop count exceeded."
async def interactive_chat():
    """Runs a command-line chat session with the ADCB Card Recommendation Agent."""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("Error: GEMINI_API_KEY environment variable is not set. Please set it in your environment or .env file.")
        return

    print("Initializing Gemini Client...")
    client = genai.Client(api_key=api_key)
    
    print("Spawning FastMCP Server and Client...")
    mcp_client = ADCBMCPClient()
    
    try:
        await mcp_client.connect()
        print("\n========================================================")
        print("  ADCB Card Recommendation Agent Interactive Chat CLI")
        print("  Type 'quit' or 'exit' to end the conversation.")
        print("========================================================\n")
        
        history = []

        first_resp = await run_agent_turn(client, history, "Hello", mcp_client)
        print(f"Agent: {first_resp}\n")
        while True:
            try:
                user_input = input("You: ")
                if user_input.strip().lower() in ["quit", "exit"]:
                    print("Exiting chat. Goodbye!")
                    break
                if not user_input.strip():
                    continue
                
                response = await run_agent_turn(client, history, user_input, mcp_client)
                print(f"\nAgent: {response}\n")
            except KeyboardInterrupt:
                print("\nExiting chat. Goodbye!")
                break
            except Exception as e:
                print(f"\nError: {e}\n")
                
    finally:
        await mcp_client.disconnect()

if __name__ == "__main__":
    if sys.platform == 'win32':
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
    asyncio.run(interactive_chat())