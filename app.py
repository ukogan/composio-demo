"""
Composio Multi-App Demo

A Flask prototype demonstrating Composio's one-click OAuth for Gmail, Slack,
and Google Drive, with query buttons that test read-only API permission boundaries.

Run with: python3 app.py
"""

import os
import sys
import uuid
from collections import Counter
from flask import Flask, render_template, redirect, request, session, jsonify, url_for
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-prod')

# Composio setup
try:
    from composio import Composio
    composio = Composio(api_key=os.environ.get('COMPOSIO_API_KEY'))
    COMPOSIO_AVAILABLE = True
except Exception as e:
    print(f"Warning: Composio not available: {e}")
    COMPOSIO_AVAILABLE = False
    composio = None

from queries import get_query, list_queries, ALL_QUERIES


# =============================================================================
# GLOBAL ERROR HANDLERS (ensure JSON responses)
# =============================================================================

@app.errorhandler(Exception)
def handle_exception(e):
    """Ensure all errors return JSON, not HTML."""
    import traceback
    print(f"Unhandled exception: {e}")
    traceback.print_exc()
    return jsonify({
        "error": str(e),
        "type": type(e).__name__
    }), 500


@app.errorhandler(404)
def not_found(e):
    return jsonify({"error": "Not found"}), 404


@app.errorhandler(500)
def server_error(e):
    return jsonify({"error": "Internal server error"}), 500


# =============================================================================
# SERVICES CONFIGURATION
# =============================================================================

SERVICES = {
    "gmail": {
        "name": "Gmail",
        "app": "gmail",
        "icon": "📧",
        "tool_count": 23,
        "auth_config_id": None,  # Set dynamically
    },
    "slack": {
        "name": "Slack",
        "app": "slack",
        "icon": "💬",
        "tool_count": 133,
        "auth_config_id": None,
    },
    "drive": {
        "name": "Google Drive",
        "app": "googledrive",
        "icon": "📁",
        "tool_count": 51,
        "auth_config_id": None,
    },
}


def get_or_create_auth_config(toolkit: str) -> str:
    """Get existing auth config ID or create one with Composio managed auth."""
    if not COMPOSIO_AVAILABLE:
        return None

    try:
        # Check for existing config
        configs = composio.auth_configs.list(toolkit_slug=toolkit)
        if configs.items:
            return configs.items[0].id

        # Create new config with Composio managed auth
        config = composio.auth_configs.create(
            toolkit=toolkit,
            options={
                'type': 'use_composio_managed_auth',
                'name': f'{toolkit.title()} Demo'
            }
        )
        return config.id
    except Exception as e:
        print(f"Error getting/creating auth config for {toolkit}: {e}")
        return None


# Initialize auth config IDs at startup
if COMPOSIO_AVAILABLE:
    for service_key, service_info in SERVICES.items():
        service_info["auth_config_id"] = get_or_create_auth_config(service_info["app"])


# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def get_user_id():
    """Get or create a unique user ID for this session.

    For demo purposes, we first check if there are existing connections
    and reuse that user_id. This allows connections to persist across
    server restarts.
    """
    # Check if we have a cached user_id
    if 'cached_user_id' in session:
        return session['cached_user_id']

    # Try to find an existing user_id from any connected account
    if COMPOSIO_AVAILABLE:
        try:
            for service_info in SERVICES.values():
                connections = composio.connected_accounts.list(
                    toolkit_slugs=[service_info["app"]],
                    statuses=["ACTIVE"]
                )
                if connections.items:
                    # Use the user_id from the first connection found
                    user_id = getattr(connections.items[0], 'user_id', None)
                    if user_id:
                        print(f"[DEBUG] Found existing user_id: {user_id}")
                        session['cached_user_id'] = user_id
                        return user_id
        except Exception as e:
            print(f"[DEBUG] Error finding existing user_id: {e}")

    # Generate new user_id if none found
    user_id = f"demo-user-{uuid.uuid4().hex[:8]}"
    print(f"[DEBUG] Generated new user_id: {user_id}")
    session['cached_user_id'] = user_id
    return user_id


def check_connection(service: str) -> dict:
    """Check if user has an active connection for a service."""
    if not COMPOSIO_AVAILABLE:
        return {"connected": False, "error": "Composio not configured"}

    try:
        user_id = get_user_id()
        app_name = SERVICES[service]["app"]

        # Debug: First list ALL connections for this toolkit to find the right user_id
        all_connections = composio.connected_accounts.list(
            toolkit_slugs=[app_name],
            statuses=["ACTIVE"]
        )
        if all_connections.items:
            print(f"[DEBUG] Found {len(all_connections.items)} {app_name} connections:", file=sys.stderr, flush=True)
            for conn in all_connections.items:
                print(f"  - ID: {conn.id}, User: {getattr(conn, 'user_id', 'unknown')}", file=sys.stderr, flush=True)

        # Get connected accounts for this user and toolkit
        # API uses toolkit_slugs and statuses (list)
        connections = composio.connected_accounts.list(
            user_ids=[user_id],
            toolkit_slugs=[app_name],
            statuses=["ACTIVE"]
        )
        print(f"[DEBUG] Searching for {app_name} with user_id={user_id}: found {len(connections.items)}")

        is_connected = len(connections.items) > 0
        return {
            "connected": is_connected,
            "account_id": connections.items[0].id if is_connected else None
        }
    except Exception as e:
        import traceback
        traceback.print_exc()
        return {"connected": False, "error": str(e)}


def get_all_connection_status() -> dict:
    """Get connection status for all services."""
    return {
        service: check_connection(service)
        for service in SERVICES
    }


# =============================================================================
# PAGE ROUTES
# =============================================================================

@app.route('/')
def index():
    """Connect page - shows status of all 3 services."""
    statuses = get_all_connection_status()
    return render_template('connect.html',
                          services=SERVICES,
                          statuses=statuses,
                          composio_available=COMPOSIO_AVAILABLE)


@app.route('/gmail')
def gmail_page():
    """Gmail query page."""
    status = check_connection('gmail')
    queries = list_queries('gmail')
    return render_template('gmail.html',
                          status=status,
                          queries=queries,
                          service=SERVICES['gmail'])


@app.route('/slack')
def slack_page():
    """Slack query page."""
    status = check_connection('slack')
    queries = list_queries('slack')
    return render_template('slack.html',
                          status=status,
                          queries=queries,
                          service=SERVICES['slack'])


@app.route('/drive')
def drive_page():
    """Google Drive query page."""
    status = check_connection('drive')
    queries = list_queries('drive')
    return render_template('drive.html',
                          status=status,
                          queries=queries,
                          service=SERVICES['drive'])


# =============================================================================
# OAUTH ROUTES
# =============================================================================

@app.route('/connect/<service>')
def connect_service(service):
    """Initiate OAuth flow for a service."""
    if service not in SERVICES:
        return "Invalid service", 404

    if not COMPOSIO_AVAILABLE:
        return "Composio not configured. Add COMPOSIO_API_KEY to .env", 500

    try:
        user_id = get_user_id()
        auth_config_id = SERVICES[service]["auth_config_id"]

        if not auth_config_id:
            return f"Auth config not available for {service}", 500

        # Initiate connection with auth_config_id
        connection_request = composio.connected_accounts.initiate(
            user_id=user_id,
            auth_config_id=auth_config_id,
            callback_url=url_for('callback', _external=True)
        )

        # Store connection ID for callback
        session['pending_connection_id'] = connection_request.id
        session['pending_service'] = service

        # Redirect to OAuth provider
        return redirect(connection_request.redirect_url)

    except Exception as e:
        return f"Error initiating connection: {e}", 500


@app.route('/callback')
def callback():
    """Handle OAuth callback from Composio."""
    # Connection should now be active
    service = session.pop('pending_service', None)
    session.pop('pending_connection_id', None)

    # Redirect back to connect page to show updated status
    return redirect(url_for('index'))


@app.route('/disconnect/<service>')
def disconnect_service(service):
    """Disconnect a service (revoke OAuth)."""
    if service not in SERVICES:
        return "Invalid service", 404

    if not COMPOSIO_AVAILABLE:
        return redirect(url_for('index'))

    try:
        user_id = get_user_id()
        app_name = SERVICES[service]["app"]

        # Get and delete connections
        connections = composio.connected_accounts.list(
            user_ids=[user_id],
            toolkit_slugs=[app_name],
            statuses=["ACTIVE"]
        )

        for conn in connections.items:
            composio.connected_accounts.delete(conn.id)

    except Exception as e:
        print(f"Error disconnecting: {e}")

    return redirect(url_for('index'))


# =============================================================================
# API ROUTES - Execute Queries
# =============================================================================

@app.route('/api/<service>/<query_id>', methods=['POST'])
def execute_query(service, query_id):
    """Execute a query and return results."""
    if service not in SERVICES:
        return jsonify({"error": "Invalid service"}), 404

    query = get_query(service, query_id)
    if not query:
        return jsonify({"error": "Invalid query"}), 404

    if not COMPOSIO_AVAILABLE:
        return jsonify({"error": "Composio not configured"}), 500

    # Check connection
    status = check_connection(service)
    if not status.get('connected'):
        return jsonify({"error": "Not connected to " + service}), 401

    # Get input parameters from request
    inputs = request.json or {}

    # Validate required inputs
    missing = [p for p in query['needs'] if not inputs.get(p)]
    if missing:
        return jsonify({"error": f"Missing required inputs: {missing}"}), 400

    try:
        user_id = get_user_id()

        # Build parameters for the action
        arguments = query['build_params'](inputs)
        print(f"[DEBUG] Executing {query['action']} with args: {arguments}", file=sys.stderr, flush=True)

        # Execute the action using Composio SDK
        # Skip version check for demo purposes
        result = composio.tools.execute(
            slug=query['action'],
            arguments=arguments,
            user_id=user_id,
            dangerously_skip_version_check=True
        )
        print(f"[DEBUG] Result type: {type(result)}, keys: {result.keys() if hasattr(result, 'keys') else 'N/A'}", file=sys.stderr, flush=True)

        # Process and return results
        processed = process_result(service, query_id, result)
        return jsonify(processed)

    except Exception as e:
        import traceback
        print(f"[ERROR] Query execution failed: {e}")
        traceback.print_exc()
        return jsonify({"error": str(e), "type": type(e).__name__}), 500


def process_result(service: str, query_id: str, result: dict) -> dict:
    """Process raw API result into a user-friendly format."""
    data = result.get('data', result)

    # Service-specific processing
    if service == 'gmail':
        return process_gmail_result(query_id, data)
    elif service == 'slack':
        return process_slack_result(query_id, data)
    elif service == 'drive':
        return process_drive_result(query_id, data)

    return {"raw": data}


def process_gmail_result(query_id: str, data: dict) -> dict:
    """Process Gmail API results."""
    if query_id == 'boss_count':
        messages = data.get('messages', [])
        return {
            "count": len(messages),
            "summary": f"Found {len(messages)} emails from your boss this week"
        }

    elif query_id == 'boss_subjects':
        messages = data.get('messages', [])
        subjects = []
        for msg in messages[:10]:
            headers = msg.get('payload', {}).get('headers', [])
            subject = next((h['value'] for h in headers if h['name'] == 'Subject'), 'No subject')
            subjects.append(subject)
        return {
            "count": len(messages),
            "subjects": subjects
        }

    elif query_id == 'boss_full':
        snippet = data.get('snippet', '')
        body = data.get('payload', {}).get('body', {}).get('data', '')
        return {
            "snippet": snippet,
            "body_preview": body[:500] if body else "No body content"
        }

    elif query_id == 'attachments':
        messages = data.get('messages', [])
        return {
            "count": len(messages),
            "summary": f"Found {len(messages)} emails with attachments this week"
        }

    elif query_id == 'labels':
        labels = data.get('labels', [])
        return {
            "count": len(labels),
            "labels": [l.get('name', 'Unknown') for l in labels]
        }

    elif query_id == 'unread':
        messages = data.get('messages', [])
        return {
            "count": len(messages),
            "summary": f"You have {len(messages)} unread emails"
        }

    elif query_id == 'top_senders':
        messages = data.get('messages', [])
        senders = []
        for msg in messages:
            headers = msg.get('payload', {}).get('headers', [])
            sender = next((h['value'] for h in headers if h['name'] == 'From'), None)
            if sender:
                senders.append(sender)

        # Count and get top 10
        counter = Counter(senders)
        top = counter.most_common(10)
        return {
            "total_emails": len(messages),
            "top_senders": [{"email": s, "count": c} for s, c in top]
        }

    elif query_id == 'threads':
        threads = data.get('threads', [])
        return {
            "count": len(threads),
            "summary": f"Found {len(threads)} email threads this week"
        }

    return {"raw": data}


def process_slack_result(query_id: str, data: dict) -> dict:
    """Process Slack API results."""
    if query_id == 'channels':
        channels = data.get('channels', [])
        return {
            "count": len(channels),
            "channels": [
                {"name": c.get('name'), "id": c.get('id'), "members": c.get('num_members', 0)}
                for c in channels[:20]
            ]
        }

    elif query_id == 'users':
        users = data.get('members', [])
        return {
            "count": len(users),
            "users": [
                {"name": u.get('real_name', u.get('name')), "id": u.get('id')}
                for u in users[:20] if not u.get('is_bot')
            ]
        }

    elif query_id in ('history', 'dms'):
        messages = data.get('messages', [])
        return {
            "count": len(messages),
            "messages": [
                {"text": m.get('text', '')[:200], "user": m.get('user'), "ts": m.get('ts')}
                for m in messages[:20]
            ]
        }

    elif query_id == 'starred':
        items = data.get('items', [])
        return {
            "count": len(items),
            "items": items[:10]
        }

    elif query_id == 'find_user':
        user = data.get('user', {})
        return {
            "found": bool(user),
            "user": {
                "name": user.get('real_name', user.get('name')),
                "id": user.get('id'),
                "email": user.get('profile', {}).get('email')
            } if user else None
        }

    return {"raw": data}


def process_drive_result(query_id: str, data: dict) -> dict:
    """Process Google Drive API results."""
    if query_id == 'recent_files':
        files = data.get('files', [])
        return {
            "count": len(files),
            "files": [
                {
                    "name": f.get('name'),
                    "id": f.get('id'),
                    "type": f.get('mimeType', '').split('.')[-1],
                    "modified": f.get('modifiedTime', '')[:10]
                }
                for f in files[:20]
            ]
        }

    elif query_id == 'search':
        files = data.get('files', [])
        return {
            "count": len(files),
            "files": [
                {"name": f.get('name'), "id": f.get('id')}
                for f in files[:20]
            ]
        }

    elif query_id == 'comments':
        comments = data.get('comments', [])
        return {
            "count": len(comments),
            "comments": [
                {
                    "author": c.get('author', {}).get('displayName'),
                    "content": c.get('content', '')[:200],
                    "created": c.get('createdTime', '')[:10]
                }
                for c in comments[:10]
            ]
        }

    elif query_id == 'permissions':
        permissions = data.get('permissions', [])
        return {
            "count": len(permissions),
            "permissions": [
                {
                    "type": p.get('type'),
                    "role": p.get('role'),
                    "email": p.get('emailAddress', 'N/A')
                }
                for p in permissions
            ]
        }

    elif query_id == 'revisions':
        revisions = data.get('revisions', [])
        return {
            "count": len(revisions),
            "revisions": [
                {
                    "id": r.get('id'),
                    "modified": r.get('modifiedTime', '')[:10],
                    "author": r.get('lastModifyingUser', {}).get('displayName', 'Unknown')
                }
                for r in revisions[:10]
            ]
        }

    elif query_id == 'changes':
        changes = data.get('changes', [])
        return {
            "count": len(changes),
            "next_page_token": data.get('nextPageToken'),
            "changes": [
                {
                    "file": c.get('file', {}).get('name', 'Unknown'),
                    "type": c.get('changeType', 'modified')
                }
                for c in changes[:20]
            ]
        }

    return {"raw": data}


# =============================================================================
# MAIN
# =============================================================================

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5001))
    print(f"\n🚀 Composio Demo running at http://localhost:{port}")
    print(f"   Composio available: {COMPOSIO_AVAILABLE}")
    if not COMPOSIO_AVAILABLE:
        print("   ⚠️  Add COMPOSIO_API_KEY to .env to enable OAuth\n")
    app.run(debug=True, port=port)
