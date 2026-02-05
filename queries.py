"""
Query definitions for Composio Multi-App Demo

Each query defines:
- action: The Composio tool action to execute
- needs: Required input parameters from the user
- label: Display name for the UI
- description: What capability this tests
- build_params: Function to construct the action parameters
"""

from datetime import datetime, timedelta


def week_ago():
    """Return date string for 7 days ago in Gmail query format."""
    return (datetime.now() - timedelta(days=7)).strftime('%Y/%m/%d')


def month_ago():
    """Return date string for 30 days ago."""
    return (datetime.now() - timedelta(days=30)).strftime('%Y/%m/%d')


# =============================================================================
# GMAIL QUERIES (23 tools available, testing 8 read-only capabilities)
# =============================================================================

GMAIL_QUERIES = {
    "boss_count": {
        "action": "GMAIL_FETCH_EMAILS",
        "needs": ["boss_email"],
        "label": "Count emails from boss",
        "description": "Tests: search by sender + date range",
        "build_params": lambda inputs: {
            "query": f"from:{inputs['boss_email']} after:{week_ago()}",
            "max_results": 10,
            "user_id": "me"
        }
    },
    "boss_subjects": {
        "action": "GMAIL_FETCH_EMAILS",
        "needs": ["boss_email"],
        "label": "Boss email subjects",
        "description": "Tests: read subject line metadata",
        "build_params": lambda inputs: {
            "query": f"from:{inputs['boss_email']} after:{week_ago()}",
            "max_results": 10,
            "user_id": "me"
        }
    },
    "boss_full": {
        "action": "GMAIL_FETCH_MESSAGE_BY_MESSAGE_ID",
        "needs": ["message_id"],
        "label": "Full email content",
        "description": "Tests: read email body content",
        "build_params": lambda inputs: {
            "message_id": inputs['message_id'],
            "user_id": "me"
        }
    },
    "attachments": {
        "action": "GMAIL_FETCH_EMAILS",
        "needs": [],
        "label": "Emails with attachments",
        "description": "Tests: attachment metadata access",
        "build_params": lambda inputs: {
            "query": f"has:attachment after:{week_ago()}",
            "max_results": 10,
            "user_id": "me"
        }
    },
    "labels": {
        "action": "GMAIL_LIST_LABELS",
        "needs": [],
        "label": "List all labels",
        "description": "Tests: label enumeration",
        "build_params": lambda inputs: {
            "user_id": "me"
        }
    },
    "unread": {
        "action": "GMAIL_FETCH_EMAILS",
        "needs": [],
        "label": "Unread email count",
        "description": "Tests: label-based filtering",
        "build_params": lambda inputs: {
            "query": "is:unread",
            "max_results": 10,
            "user_id": "me"
        }
    },
    "top_senders": {
        "action": "GMAIL_FETCH_EMAILS",
        "needs": [],
        "label": "Top senders this week",
        "description": "Tests: aggregate sender analysis",
        "build_params": lambda inputs: {
            "query": f"after:{week_ago()}",
            "max_results": 10,
            "user_id": "me"
        }
    },
    "threads": {
        "action": "GMAIL_LIST_THREADS",
        "needs": [],
        "label": "Recent threads",
        "description": "Tests: thread depth retrieval",
        "build_params": lambda inputs: {
            "query": f"after:{week_ago()}",
            "max_results": 10,
            "user_id": "me"
        }
    },
}


# =============================================================================
# SLACK QUERIES (133 tools available, testing 6 read-only capabilities)
# =============================================================================

SLACK_QUERIES = {
    "channels": {
        "action": "SLACK_LIST_ALL_CHANNELS",
        "needs": [],
        "label": "List workspace channels",
        "description": "Tests: channel enumeration (all public channels, not just joined)",
        "build_params": lambda inputs: {
            "limit": 10
        }
    },
    "users": {
        "action": "SLACK_LIST_ALL_USERS",
        "needs": [],
        "label": "List workspace users",
        "description": "Tests: user listing",
        "build_params": lambda inputs: {}
    },
    "history": {
        "action": "SLACK_FETCHES_CONVERSATION_HISTORY",
        "needs": ["channel_id"],
        "label": "Channel message history",
        "description": "Tests: conversation history access",
        "build_params": lambda inputs: {
            "channel_id": inputs['channel_id'],
            "limit": 50
        }
    },
    "dms": {
        "action": "SLACK_FETCHES_CONVERSATION_HISTORY",
        "needs": ["dm_channel_id"],
        "label": "DM conversation history",
        "description": "Tests: DM access (if bot is in DM)",
        "build_params": lambda inputs: {
            "channel_id": inputs['dm_channel_id'],
            "limit": 50
        }
    },
    "starred": {
        "action": "SLACK_LIST_STARRED_ITEMS_FOR_USER",
        "needs": [],
        "label": "My starred items",
        "description": "Tests: starred/saved items access",
        "build_params": lambda inputs: {}
    },
    "find_user": {
        "action": "SLACK_FIND_USER_BY_EMAIL",
        "needs": ["email"],
        "label": "Find user by email",
        "description": "Tests: user lookup capability",
        "build_params": lambda inputs: {
            "email": inputs['email']
        }
    },
}


# =============================================================================
# GOOGLE DRIVE QUERIES (51 tools available, testing 6 read-only capabilities)
# =============================================================================

DRIVE_QUERIES = {
    "recent_files": {
        "action": "GOOGLEDRIVE_LIST_FILES",
        "needs": [],
        "label": "Recent files",
        "description": "Tests: file listing + date filter",
        "build_params": lambda inputs: {
            "page_size": 10,
            "order_by": "modifiedTime desc"
        }
    },
    "search": {
        "action": "GOOGLEDRIVE_FIND_FILE",
        "needs": ["search_query"],
        "label": "Search files by name",
        "description": "Tests: search/query capability",
        "build_params": lambda inputs: {
            "query": f"name contains '{inputs['search_query']}'",
            "page_size": 10
        }
    },
    "comments": {
        "action": "GOOGLEDRIVE_LIST_COMMENTS",
        "needs": ["file_id"],
        "label": "File comments",
        "description": "Tests: comment reading",
        "build_params": lambda inputs: {
            "file_id": inputs['file_id']
        }
    },
    "permissions": {
        "action": "GOOGLEDRIVE_LIST_PERMISSIONS",
        "needs": ["file_id"],
        "label": "File permissions",
        "description": "Tests: permission listing (who has access)",
        "build_params": lambda inputs: {
            "file_id": inputs['file_id']
        }
    },
    "revisions": {
        "action": "GOOGLEDRIVE_LIST_REVISIONS",
        "needs": ["file_id"],
        "label": "File revision history",
        "description": "Tests: version history access",
        "build_params": lambda inputs: {
            "file_id": inputs['file_id']
        }
    },
    "changes": {
        "action": "GOOGLEDRIVE_LIST_CHANGES",
        "needs": ["page_token"],
        "label": "Recent Drive changes",
        "description": "Tests: change tracking",
        "build_params": lambda inputs: {
            "page_token": inputs.get('page_token', '1')
        }
    },
}


# =============================================================================
# HELPER: Get all queries for a service
# =============================================================================

ALL_QUERIES = {
    "gmail": GMAIL_QUERIES,
    "slack": SLACK_QUERIES,
    "drive": DRIVE_QUERIES,
}


def get_query(service: str, query_id: str) -> dict:
    """Get a specific query definition."""
    queries = ALL_QUERIES.get(service, {})
    return queries.get(query_id)


def list_queries(service: str) -> list:
    """List all queries for a service with their metadata."""
    queries = ALL_QUERIES.get(service, {})
    return [
        {"id": qid, **{k: v for k, v in q.items() if k != "build_params"}}
        for qid, q in queries.items()
    ]
