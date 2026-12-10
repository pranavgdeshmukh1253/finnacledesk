"""FinnacleDesk's MCP server, built with FastMCP.

Each @mcp.tool() function becomes a tool the AI model can ask for. The model sees
the tool's name, its description (the docstring) and its inputs (the parameters),
so write the description for the model: what the tool returns, and in what format.
"""

import csv
import json
import logging
from pathlib import Path
from typing import Annotated

from dotenv import load_dotenv
from mcp.server.fastmcp import Context, FastMCP
from pydantic import BaseModel, Field

import handbook_search

load_dotenv()  # this server runs in its own process, so it loads .env itself
logger = logging.getLogger(__name__)

mcp = FastMCP("finnacle")


def asker_id_from(ctx: Context) -> str | None:
    """Who is asking. The desk puts it in the request's _meta; the model never sees it.

    _meta is an object, not a dictionary, so read it with getattr().
    """
    return getattr(ctx.request_context.meta, "asker_id", None)


class SearchHandbookInput(BaseModel):
    """The checked input of search_handbook."""
    question: str = Field(min_length=1, max_length=500)


@mcp.tool()
def search_handbook(
    question: Annotated[str, Field(min_length=1, max_length=500,
                                   description="The Finance policy question, as plain text of 1 to 500 characters.")],
    ctx: Context,
) -> str:
    """Search the FinWorks Finance Policy handbook.

    Input: question, plain text of 1 to 500 characters, for example "What is the meal limit for Grade 3?".
    Returns: a JSON list of up to 5 passages, best match first. Each passage has rule_id
    (for example FIN-001), title, text, source, and score (0 to 1). Cite rule IDs only from these passages.
    """
    logger.info("search_handbook called by %s", asker_id_from(ctx))
    checked = SearchHandbookInput(question=question)
    return json.dumps(handbook_search.search(checked.question), ensure_ascii=False)


# Module 3a: add the get_my_expense_claims tool below this line.


class GetMyExpenseClaimsInput(BaseModel):
    """The checked input of get_my_expense_claims. This tool takes no inputs."""
    pass


def _read_expense_claims() -> list[dict]:
    """Read all expense claims from data/expense_claims.csv.
    
    Returns a list of dictionaries, one per claim, with all CSV fields as strings.
    Returns an empty list if the file doesn't exist or can't be read.
    """
    claims_file = Path(__file__).parent.parent / "data" / "expense_claims.csv"
    
    try:
        with open(claims_file, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            return list(reader)
    except FileNotFoundError:
        logger.error("expense_claims.csv not found at %s", claims_file)
        return []
    except Exception as e:
        logger.error("Error reading expense_claims.csv: %s", e)
        return []


def _filter_and_sort_claims(all_claims: list[dict], employee_id: str) -> list[dict]:
    """Filter claims for one employee and sort newest first by submitted_on date.
    
    Args:
        all_claims: All claims from the CSV
        employee_id: The employee ID to filter by
        
    Returns:
        List of claims for this employee, sorted by submitted_on descending
    """
    my_claims = [c for c in all_claims if c.get("employee_id") == employee_id]
    # Sort by submitted_on descending (newest first)
    my_claims.sort(key=lambda c: c.get("submitted_on", ""), reverse=True)
    return my_claims


@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Get the expense claims of the employee who is asking.
    
    This tool takes NO input. It automatically returns claims for the authenticated employee only.
    
    Returns: a JSON list of expense claims for this employee, sorted newest first (by submitted_on date).
    Each claim is a JSON object with these fields:
    - claim_id: the unique claim identifier (e.g. "EXP-0033")
    - employee_id: the employee who submitted the claim
    - expense_date: date of the expense in YYYY-MM-DD format (e.g. "2026-12-07")
    - vendor: the merchant or vendor name
    - category: expense category (e.g. "meal", "local_conveyance", "client_entertainment")
    - amount: amount in rupees as a number (e.g. "4200")
    - status: claim status ("pending", "approved", "rejected")
    - decided_by: who approved/rejected the claim (empty for pending claims)
    - submitted_on: date the claim was submitted in YYYY-MM-DD format
    
    The list may be empty if the employee has no claims.
    """
    asker_id = asker_id_from(ctx)
    
    if asker_id is None:
        raise ValueError("No asker_id provided in request meta")
    
    logger.info("get_my_expense_claims called by %s", asker_id)
    
    all_claims = _read_expense_claims()
    my_claims = _filter_and_sort_claims(all_claims, asker_id)
    
    return json.dumps(my_claims, ensure_ascii=False)
