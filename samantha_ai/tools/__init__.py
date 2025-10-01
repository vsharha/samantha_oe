"""Tools module for Samantha AI"""
from samantha_ai.tools.base import Tool
from samantha_ai.tools.registry import ToolRegistry, get_registry
from samantha_ai.tools.dog_images import DogImagesTool
from samantha_ai.tools.cat_images import CatImagesTool
from samantha_ai.tools.wikimedia_images import WikimediaImagesTool


def initialize_tools() -> ToolRegistry:
    """Initialize and register all available tools"""
    registry = get_registry()

    # Register all tools
    registry.register(DogImagesTool())
    registry.register(CatImagesTool())
    registry.register(WikimediaImagesTool())

    return registry


__all__ = [
    'Tool',
    'ToolRegistry',
    'get_registry',
    'initialize_tools',
    'DogImagesTool',
    'CatImagesTool',
    'WikimediaImagesTool'
]
