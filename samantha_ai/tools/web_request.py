"""Web request tool for fetching URLs"""
import subprocess
import json
from typing import Dict, Any
from samantha_ai.tools.base import Tool


class WebRequestTool(Tool):
    """Fetch content from URLs for real-world data access"""

    def get_name(self) -> str:
        return "fetch_url"

    def get_description(self) -> str:
        return "Fetch content from a URL. Use this to retrieve web pages, API responses, or download data from the internet. Returns the response body as text."

    def get_parameters(self) -> Dict[str, Any]:
        return {
            "url": {
                "type": "string",
                "description": "The URL to fetch (must start with http:// or https://)",
                "required": True
            },
            "method": {
                "type": "string",
                "description": "HTTP method to use (GET or POST)",
                "default": "GET",
                "required": False
            },
            "headers": {
                "type": "string",
                "description": "Optional headers as JSON string (e.g., '{\"Authorization\": \"Bearer token\"}')",
                "required": False
            },
            "data": {
                "type": "string",
                "description": "Optional request body for POST requests",
                "required": False
            }
        }

    def execute(self, url: str, method: str = "GET", headers: str = None, data: str = None, **kwargs) -> Dict[str, Any]:
        """
        Fetch content from a URL using curl

        Args:
            url: The URL to fetch
            method: HTTP method (GET or POST)
            headers: Optional headers as JSON string
            data: Optional request body for POST

        Returns:
            Dict with success status and response content
        """
        try:
            # Validate URL
            if not url.startswith(("http://", "https://")):
                return {
                    "success": False,
                    "error": "URL must start with http:// or https://",
                    "data": None
                }

            # Build curl command
            curl_cmd = ["curl", "-sS", "-L"]  # -sS: silent but show errors, -L: follow redirects

            # Add method
            if method.upper() == "POST":
                curl_cmd.extend(["-X", "POST"])

            # Add headers if provided
            if headers:
                try:
                    headers_dict = json.loads(headers)
                    for key, value in headers_dict.items():
                        curl_cmd.extend(["-H", f"{key}: {value}"])
                except json.JSONDecodeError:
                    return {
                        "success": False,
                        "error": "Invalid JSON in headers parameter",
                        "data": None
                    }

            # Add data for POST requests
            if data and method.upper() == "POST":
                curl_cmd.extend(["-d", data])

            # Add URL
            curl_cmd.append(url)

            # Execute curl command
            result = subprocess.run(
                curl_cmd,
                capture_output=True,
                text=True,
                timeout=30
            )

            if result.returncode != 0:
                return {
                    "success": False,
                    "error": f"Request failed: {result.stderr}",
                    "data": None
                }

            # Return response
            response_text = result.stdout

            # Try to detect if it's JSON
            is_json = False
            parsed_json = None
            try:
                parsed_json = json.loads(response_text)
                is_json = True
            except json.JSONDecodeError:
                pass

            return {
                "success": True,
                "data": {
                    "url": url,
                    "method": method,
                    "content": response_text,
                    "is_json": is_json,
                    "parsed_json": parsed_json if is_json else None,
                    "length": len(response_text)
                },
                "error": None
            }

        except subprocess.TimeoutExpired:
            return {
                "success": False,
                "error": "Request timed out after 30 seconds",
                "data": None
            }
        except Exception as e:
            return {
                "success": False,
                "error": f"Unexpected error: {str(e)}",
                "data": None
            }
