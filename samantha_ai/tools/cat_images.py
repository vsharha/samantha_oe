"""Cat images tool using TheCatAPI"""
import subprocess
import json
from typing import Dict, Any
from samantha_ai.tools.base import Tool


class CatImagesTool(Tool):
    """Fetch random cat images from TheCatAPI"""

    def get_name(self) -> str:
        return "get_cat_images"

    def get_description(self) -> str:
        return "Fetch random cat images from the internet. Returns direct URLs to cat pictures that can be downloaded."

    def get_parameters(self) -> Dict[str, Any]:
        return {
            "count": {
                "type": "integer",
                "description": "Number of cat images to fetch",
                "minimum": 1,
                "maximum": 10,
                "default": 1,
                "required": False
            }
        }

    def execute(self, count: int = 1, **kwargs) -> Dict[str, Any]:
        """
        Fetch cat images from TheCatAPI

        Args:
            count: Number of images to fetch (1-10)

        Returns:
            Dict with success status and list of image URLs
        """
        try:
            # Use TheCatAPI to get random cat images
            # No API key needed for basic usage
            api_url = f"https://api.thecatapi.com/v1/images/search?limit={count}"

            # Execute curl command
            result = subprocess.run(
                ["curl", "-s", api_url],
                capture_output=True,
                text=True,
                timeout=10
            )

            if result.returncode != 0:
                return {
                    "success": False,
                    "error": f"Failed to fetch from TheCatAPI: {result.stderr}",
                    "data": None
                }

            # Parse JSON response
            response = json.loads(result.stdout)

            if not isinstance(response, list):
                return {
                    "success": False,
                    "error": f"Unexpected API response format: {response}",
                    "data": None
                }

            # Extract URLs from response
            urls = [item.get("url") for item in response if "url" in item]

            if not urls:
                return {
                    "success": False,
                    "error": "No image URLs found in API response",
                    "data": None
                }

            return {
                "success": True,
                "data": {
                    "urls": urls,
                    "count": len(urls)
                },
                "error": None
            }

        except json.JSONDecodeError as e:
            return {
                "success": False,
                "error": f"Failed to parse API response: {str(e)}",
                "data": None
            }
        except subprocess.TimeoutExpired:
            return {
                "success": False,
                "error": "Request timed out after 10 seconds",
                "data": None
            }
        except Exception as e:
            return {
                "success": False,
                "error": f"Unexpected error: {str(e)}",
                "data": None
            }
