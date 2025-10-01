"""Dog images tool using dog.ceo API"""
import subprocess
import json
from typing import Dict, Any
from samantha_ai.tools.base import Tool


class DogImagesTool(Tool):
    """Fetch random dog images from dog.ceo API"""

    def get_name(self) -> str:
        return "get_dog_images"

    def get_description(self) -> str:
        return "Fetch random dog images from the internet. Returns direct URLs to dog pictures that can be downloaded."

    def get_parameters(self) -> Dict[str, Any]:
        return {
            "count": {
                "type": "integer",
                "description": "Number of dog images to fetch",
                "minimum": 1,
                "maximum": 10,
                "default": 1,
                "required": False
            }
        }

    def execute(self, count: int = 1, **kwargs) -> Dict[str, Any]:
        """
        Fetch dog images from dog.ceo API

        Args:
            count: Number of images to fetch (1-10)

        Returns:
            Dict with success status and list of image URLs
        """
        try:
            # Use dog.ceo API to get random dog images
            api_url = f"https://dog.ceo/api/breeds/image/random/{count}"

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
                    "error": f"Failed to fetch from dog.ceo API: {result.stderr}",
                    "data": None
                }

            # Parse JSON response
            response = json.loads(result.stdout)

            if response.get("status") != "success":
                return {
                    "success": False,
                    "error": f"API returned error status: {response}",
                    "data": None
                }

            # Extract URLs
            message = response.get("message", [])
            urls = message if isinstance(message, list) else [message]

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
