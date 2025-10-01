"""Base tool class for Samantha AI"""
from abc import ABC, abstractmethod
from typing import Dict, Any, List


class Tool(ABC):
    """Abstract base class for all tools"""

    def __init__(self):
        self.name = self.get_name()
        self.description = self.get_description()
        self.parameters = self.get_parameters()

    @abstractmethod
    def get_name(self) -> str:
        """Return the tool name"""
        pass

    @abstractmethod
    def get_description(self) -> str:
        """Return a description of what the tool does"""
        pass

    @abstractmethod
    def get_parameters(self) -> Dict[str, Any]:
        """
        Return JSON schema for tool parameters

        Example:
        {
            "count": {
                "type": "integer",
                "description": "Number of images to fetch",
                "minimum": 1,
                "maximum": 10,
                "default": 1
            }
        }
        """
        pass

    @abstractmethod
    def execute(self, **kwargs) -> Dict[str, Any]:
        """
        Execute the tool with given parameters

        Returns:
            Dict with 'success', 'data', and optional 'error' keys
        """
        pass

    def get_schema(self) -> Dict[str, Any]:
        """Get the full tool schema for AI prompt"""
        return {
            "name": self.name,
            "description": self.description,
            "parameters": self.parameters
        }

    def validate_parameters(self, **kwargs) -> tuple[bool, str]:
        """
        Validate parameters against schema

        Returns:
            Tuple of (is_valid, error_message)
        """
        for param_name, param_schema in self.parameters.items():
            # Check required parameters
            if param_schema.get("required", False) and param_name not in kwargs:
                return False, f"Missing required parameter: {param_name}"

            # Check parameter types
            if param_name in kwargs:
                value = kwargs[param_name]
                param_type = param_schema.get("type")

                if param_type == "integer" and not isinstance(value, int):
                    return False, f"Parameter '{param_name}' must be an integer"
                elif param_type == "string" and not isinstance(value, str):
                    return False, f"Parameter '{param_name}' must be a string"

                # Check min/max for integers
                if param_type == "integer":
                    if "minimum" in param_schema and value < param_schema["minimum"]:
                        return False, f"Parameter '{param_name}' must be >= {param_schema['minimum']}"
                    if "maximum" in param_schema and value > param_schema["maximum"]:
                        return False, f"Parameter '{param_name}' must be <= {param_schema['maximum']}"

        return True, ""

    def safe_execute(self, **kwargs) -> Dict[str, Any]:
        """Execute with parameter validation"""
        is_valid, error_msg = self.validate_parameters(**kwargs)
        if not is_valid:
            return {
                "success": False,
                "error": error_msg,
                "data": None
            }

        try:
            return self.execute(**kwargs)
        except Exception as e:
            return {
                "success": False,
                "error": f"Tool execution failed: {str(e)}",
                "data": None
            }
