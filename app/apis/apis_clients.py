# backend/chat_service/app/apis/apis_clients.py

import requests
from backend.chat_service.app.core.config import url_mongodb_service


class Api:
    """
    Wrapper around the MongoDB service HTTP API.

    Used by GeminiTools to:
    - register complaints
    - check complaint status
    """

    def __init__(self) -> None:
        # Fail fast if mandatory environment variable is missing
        if not url_mongodb_service:
            raise RuntimeError("MONGODB_SERVICE URL is not configured in .env")

        # Ensure no duplicate trailing slash
        self.base = url_mongodb_service.rstrip("/")

    # -----------------------------------------------------
    # POST /register-complaint-mongodb/
    # -----------------------------------------------------
    def register_complaints(self, tool_args):
        """
        tool_args is the function_call.args from Gemini (behaves like a dict).

        Expected Input:
        {
            "name": "User Name",
            "mobile_number": "9876543210",
            "complaints": {
                "complaint_details": "My laptop is not turning on"
            }
        }
        """
        try:
            args = dict(tool_args or {})

            complaints = args.get("complaints", {})
            if not isinstance(complaints, dict):
                complaints = {
                    "complaint_details": args.get("complaint_details")
                }

            payload = {
                "name": args.get("name"),
                "mobile_number": args.get("mobile_number"),
                "complaints": {
                    "complaint_details": complaints.get("complaint_details"),
                },
            }

            resp = requests.post(
                f"{self.base}/register-complaint-mongodb/",
                json=payload,
                timeout=10,
            )
            resp.raise_for_status()
            return resp.json()

        except Exception as e:
            return {"error": f"register_complaints failed: {e}"}

    # -----------------------------------------------------
    # POST /check-complaint-status-mongodb/
    # -----------------------------------------------------
    def check_status(self, tool_args):
        """
        Expected Input:
        {
            "mobile_number": "9876543210",
            "complaint_id": "uuid-string"
        }
        """
        try:
            args = dict(tool_args or {})

            payload = {
                "mobile_number": args.get("mobile_number"),
                "complaint_id": args.get("complaint_id"),
            }

            resp = requests.post(
                f"{self.base}/check-complaint-status-mongodb/",
                json=payload,
                timeout=10,
            )
            resp.raise_for_status()
            return resp.json()

        except Exception as e:
            return {"error": f"check_status failed: {e}"}
