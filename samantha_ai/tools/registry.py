"""Tool registry for managing available tools"""
from typing import Dict, List, Optional, Any
from samantha_ai.tools.base import Tool


class ToolRegistry:
    """Registry for managing and accessing tools"""

    def __init__(self):
        self._tools: Dict[str, Tool] = {}

    def register(self, tool: Tool) -> None:
        """
        Register a tool

        Args:
            tool: Tool instance to register
        """
        self._tools[tool.name] = tool

    def get_tool(self, name: str) -> Optional[Tool]:
        """
        Get a tool by name

        Args:
            name: Tool name

        Returns:
            Tool instance or None if not found
        """
        return self._tools.get(name)

    def list_tools(self) -> List[str]:
        """Get list of all registered tool names"""
        return list(self._tools.keys())

    def get_all_schemas(self) -> List[Dict[str, Any]]:
        """Get schemas for all registered tools"""
        return [tool.get_schema() for tool in self._tools.values()]

    def execute_tool(self, name: str, **kwargs) -> Dict[str, Any]:
        """
        Execute a tool by name

        Args:
            name: Tool name
            **kwargs: Tool parameters

        Returns:
            Result dictionary with success, data, and optional error
        """
        tool = self.get_tool(name)
        if not tool:
            return {
                "success": False,
                "error": f"Tool '{name}' not found",
                "data": None
            }

        return tool.safe_execute(**kwargs)

    def generate_tool_documentation(self) -> str:
        """Generate markdown documentation for all tools"""
        docs = ["## Available Tools\n"]

        for tool in self._tools.values():
            docs.append(f"### {tool.name}")
            docs.append(f"{tool.description}\n")
            docs.append("**Parameters:**")

            for param_name, param_schema in tool.parameters.items():
                param_type = param_schema.get("type", "any")
                param_desc = param_schema.get("description", "")
                required = " (required)" if param_schema.get("required", False) else ""
                default = f" [default: {param_schema.get('default')}]" if "default" in param_schema else ""

                docs.append(f"- `{param_name}` ({param_type}){required}: {param_desc}{default}")

                # Add constraints
                if "minimum" in param_schema:
                    docs.append(f"  - Minimum: {param_schema['minimum']}")
                if "maximum" in param_schema:
                    docs.append(f"  - Maximum: {param_schema['maximum']}")

            docs.append("")  # Empty line between tools

        return "\n".join(docs)


# Global registry instance
_global_registry = ToolRegistry()


def get_registry() -> ToolRegistry:
    """Get the global tool registry"""
    return _global_registry
