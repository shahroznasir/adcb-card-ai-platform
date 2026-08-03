import sys
import os

current_dir = os.path.dirname(os.path.abspath(__file__))
project_dir = os.path.dirname(current_dir)
if project_dir not in sys.path:
    sys.path.insert(0, project_dir)
from mcp.server.fastmcp import FastMCP
from app.tools import (
    list_card_categories,
    get_cards_by_type,
    search_cards,
    get_card_details,
    check_eligibility,
    compare_cards,
    calculate_savings,
    submit_application
)
mcp = FastMCP("ADCB Card Recommendation Server")
mcp.tool(name="list_card_categories")(list_card_categories)
mcp.tool(name="get_cards_by_type")(get_cards_by_type)
mcp.tool(name="search_cards")(search_cards)
mcp.tool(name="get_card_details")(get_card_details)
mcp.tool(name="check_eligibility")(check_eligibility)
mcp.tool(name="compare_cards")(compare_cards)
mcp.tool(name="calculate_savings")(calculate_savings)
mcp.tool(name="submit_application")(submit_application)

if __name__ == "__main__":
    mcp.run()
