"""Tools module for Samantha AI"""
from samantha_ai.tools.base import Tool
from samantha_ai.tools.registry import ToolRegistry, get_registry
from samantha_ai.tools.dog_images import DogImagesTool
from samantha_ai.tools.cat_images import CatImagesTool
from samantha_ai.tools.wikimedia_images import WikimediaImagesTool
from samantha_ai.tools.web_request import WebRequestTool
from samantha_ai.tools.file_analyzer import FileAnalyzerTool
from samantha_ai.tools.system_info import SystemInfoTool
from samantha_ai.tools.text_processing import TextProcessingTool


def initialize_tools() -> ToolRegistry:
    """Initialize and register all available tools"""
    registry = get_registry()

    # Register all tools
    registry.register(DogImagesTool())
    registry.register(CatImagesTool())
    registry.register(WikimediaImagesTool())
    registry.register(WebRequestTool())
    registry.register(FileAnalyzerTool())
    registry.register(SystemInfoTool())
    registry.register(TextProcessingTool())

    return registry


__all__ = [
    'Tool',
    'ToolRegistry',
    'get_registry',
    'initialize_tools',
    'DogImagesTool',
    'CatImagesTool',
    'WikimediaImagesTool',
    'WebRequestTool',
    'FileAnalyzerTool',
    'SystemInfoTool',
    'TextProcessingTool'
]
