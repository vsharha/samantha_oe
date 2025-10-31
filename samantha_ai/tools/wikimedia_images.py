"""Wikimedia Commons images tool"""
import subprocess
import json
import urllib.parse
import random
from typing import Dict, Any
from samantha_ai.tools.base import Tool


class WikimediaImagesTool(Tool):
    """Search and fetch images from Wikimedia Commons"""

    def get_name(self) -> str:
        return "search_wikimedia_images"

    def get_description(self) -> str:
        return "Search Wikimedia Commons for images based on a query. Use this as a fallback when specialized tools (dog/cat) are not available. Returns direct URLs to images."

    def get_parameters(self) -> Dict[str, Any]:
        return {
            "query": {
                "type": "string",
                "description": "Search query (e.g., 'turtle', 'mountain', 'sunset')",
                "required": True
            },
            "count": {
                "type": "integer",
                "description": "Number of images to fetch",
                "minimum": 1,
                "maximum": 20,
                "default": 5,
                "required": False
            }
        }

    def execute(self, query: str, count: int = 5, **kwargs) -> Dict[str, Any]:
        """
        Search Wikimedia Commons for images and return random selection

        Args:
            query: Search query
            count: Number of images to fetch (1-20)

        Returns:
            Dict with success status and list of image URLs with metadata
        """
        try:
            # URL encode the query
            encoded_query = urllib.parse.quote(query)

            # Collect images until we have enough
            images = []
            continue_token = None
            max_iterations = 5  # Prevent infinite loops
            iteration = 0
            batch_size = min(50, count * 10)  # Fetch in batches

            while len(images) < count and iteration < max_iterations:
                iteration += 1

                # Build search URL with continuation if available
                search_url = (
                    f"https://commons.wikimedia.org/w/api.php?"
                    f"action=query&"
                    f"generator=search&"
                    f"gsrsearch={encoded_query}&"
                    f"gsrnamespace=6&"
                    f"gsrlimit={batch_size}&"
                    f"prop=imageinfo&"
                    f"iiprop=url|size|mime&"
                    f"format=json"
                )

                if continue_token:
                    search_url += f"&continue={continue_token.get('continue', '')}"
                    if 'gsroffset' in continue_token:
                        search_url += f"&gsroffset={continue_token['gsroffset']}"

                # Execute curl command
                result = subprocess.run(
                    ["curl", "-s", search_url],
                    capture_output=True,
                    text=True,
                    timeout=15
                )

                if result.returncode != 0:
                    # If we already have some images, return them
                    if images:
                        break
                    return {
                        "success": False,
                        "error": f"Failed to fetch from Wikimedia Commons: {result.stderr}",
                        "data": None
                    }

                # Parse JSON response
                response = json.loads(result.stdout)

                # Check for API errors
                if "error" in response:
                    # If we already have some images, return them
                    if images:
                        break
                    return {
                        "success": False,
                        "error": f"Wikimedia API error: {response['error'].get('info', 'Unknown error')}",
                        "data": None
                    }

                # Extract pages from query results
                pages = response.get("query", {}).get("pages", {})

                if not pages:
                    # No more results available
                    break

                # Extract image URLs and metadata from this batch
                for page_id, page_data in pages.items():
                    imageinfo = page_data.get("imageinfo", [])
                    if imageinfo:
                        info = imageinfo[0]
                        # Only include actual images (not videos, etc.)
                        mime_type = info.get("mime", "")
                        width = info.get("width", 0)
                        height = info.get("height", 0)

                        # Filter by mime type and reasonable size (up to 4K: 3840x2160)
                        if mime_type.startswith("image/") and width <= 3840 and height <= 2160:
                            images.append({
                                "url": info.get("url"),
                                "title": page_data.get("title", "").replace("File:", ""),
                                "width": width,
                                "height": height,
                                "mime_type": mime_type
                            })

                # Check if there are more results to fetch
                if "continue" in response:
                    continue_token = response["continue"]
                else:
                    # No more results available
                    break

            if not images:
                return {
                    "success": False,
                    "error": f"No valid images found for query: {query}",
                    "data": None
                }

            # Randomize the images
            random.shuffle(images)

            # Take only the requested count
            selected_images = images[:count]

            # Extract just URLs for simple usage
            urls = [img["url"] for img in selected_images]

            return {
                "success": True,
                "data": {
                    "urls": urls,
                    "count": len(urls),
                    "images": selected_images,
                    "query": query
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
                "error": "Request timed out after 15 seconds",
                "data": None
            }
        except Exception as e:
            return {
                "success": False,
                "error": f"Unexpected error: {str(e)}",
                "data": None
            }
