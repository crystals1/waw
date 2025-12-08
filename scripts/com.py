import os
from composio import Composio
from composio_client import AsyncComposio
from dotenv import load_dotenv

# ===== Configuration =====
# Use a stable user id from *your* system (DB user id, UUID, etc.)
USER_ID = "user-ea-from-your-app"
load_dotenv()

# Optional: you can also pass api_key explicitly, but if COMPOSIO_API_KEY
# is set in the environment, Composio() will automatically pick it up.
COMPOSIO_API_KEY = os.getenv("COMPOSIO_API_KEY")

def create_composio_client() -> Composio:
    """
    Initialize the Composio SDK client.
    """
    if not COMPOSIO_API_KEY:
        raise RuntimeError(
            "COMPOSIO_API_KEY is not set. "
            "Export it in your environment before running this script."
        )

    # Main entry point for the Python SDK
    composio = Composio(api_key=COMPOSIO_API_KEY)
    return composio


def list_outlook_calendar_events(
    composio: Composio, user_id: str, connected_account_id: str
):
    """
    Call the OUTLOOK_LIST_EVENTS tool to list calendar events.

    Tool slug and parameters come from the Outlook toolkit docs.
    - slug: OUTLOOK_LIST_EVENTS
    - arguments:
        - timezone (optional, default 'UTC')
        - calendar_id (optional; omit for primary calendar)
        - filter/orderby/select/skip/top/... (all optional)
    """

    print("=== Step 2: Listing Outlook events with OUTLOOK_LIST_EVENTS ===")
    com = AsyncComposio()
    result = composio.tools.execute(
        slug="OUTLOOK_LIST_EVENTS",
        user_id=user_id,
        connected_account_id=connected_account_id,
        arguments={
            "timezone": "UTC",
            # You can add more parameters here as needed
        },
        dangerously_skip_version_check=True
    )
    # composio.connected_accounts.initiate()


    # `result` is a dict-like object with whatever Outlook returns via Microsoft Graph.
    # The structure is roughly: {"data": {...}, "successful": True/False, "error": "..."}
    print("Raw result from OUTLOOK_LIST_EVENTS:")
    print(result)

    # If you want to pretty-print just the events:
    try:
        data = result.get("data") or {}
        events = data.get("value") or data.get("events") or []
        print()
        print(f"Found {len(events)} event(s):")
        for idx, ev in enumerate(events, start=1):
            subject = ev.get("subject") or "(no subject)"
            start = ev.get("start", {}).get("dateTime")
            end = ev.get("end", {}).get("dateTime")
            print(f"{idx}. {subject} | {start} -> {end}")
    except Exception as e:
        print("Could not parse events list:", e)

    return result


async def main():
    # composio = create_composio_client()
    load_dotenv()
    composio = Composio()
    toolkit = composio.toolkits.get(slug="slack")

    # Extract and print version information

    print(f"Toolkit: {toolkit.name}")

    print(f"Current Version: {toolkit.meta.version}")

    print(f"Available Versions: {toolkit.meta.available_versions}")
    # github_tools = await composio.tools.list(
    #     toolkit_slug="OUTLOOK",limit=100
    #     # user_id="ac_ZIs4yrRchWgc",  # Required: Your user ID (e.g., from connected accounts)
    #     # toolkits=["outlook"], limit=100  # The integration/toolkit slug (case-sensitive)
    # )

    # Print the tools (each is a Tool object with slug, description, input schema, etc.)

    # for tool in github_tools:
    #     print(f"Tool: {tool}")
    # --- If you already connected Outlook before and just want the first ACTIVE account,
    # you can try to fetch it instead of re-authenticating:
    #
    # active_accounts = composio.connected_accounts.list(
    #     user_ids=[USER_ID],
    #     statuses=["ACTIVE"],
    # )
    # if active_accounts.items:
    #     connected_account_id = active_accounts.items[0].id
    #     print("Reusing existing connected account:", connected_account_id)
    # else:
    #     connected_account_id = connect_outlook_and_get_connected_account_id(composio, USER_ID)
    #
    # For simplicity we’ll always initiate a fresh connection here:
    # connection_request = composio.connected_accounts.initiate(
    #     user_id="user123",
    #     auth_config_id="ac_123...",
    #     callback_url="https://your-app.com/callback",
    # )
    # connected_account_id = connect_outlook_and_get_connected_account_id(composio, USER_ID)
    # list_outlook_calendar_events(composio, USER_ID, "ca_-JG3VRw6DJwH")


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())

