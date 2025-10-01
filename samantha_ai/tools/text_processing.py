"""Text processing tool for parsing and extracting from files"""
import subprocess
import os
from typing import Dict, Any
from samantha_ai.tools.base import Tool


class TextProcessingTool(Tool):
    """Parse and extract information from text files"""

    def get_name(self) -> str:
        return "process_text"

    def get_description(self) -> str:
        return "Process text files to extract specific information. Can search for patterns, count occurrences, extract lines matching criteria, or summarize file content."

    def get_parameters(self) -> Dict[str, Any]:
        return {
            "operation": {
                "type": "string",
                "description": "Operation to perform: 'search' (find pattern), 'count' (count occurrences), 'extract' (get matching lines), 'summary' (file statistics)",
                "required": True
            },
            "file_path": {
                "type": "string",
                "description": "Path to the text file to process",
                "required": True
            },
            "pattern": {
                "type": "string",
                "description": "Pattern to search for (required for 'search', 'count', 'extract' operations)",
                "required": False
            },
            "case_sensitive": {
                "type": "string",
                "description": "Whether search should be case sensitive ('yes' or 'no')",
                "default": "no",
                "required": False
            }
        }

    def execute(self, operation: str, file_path: str, pattern: str = None, case_sensitive: str = "no", **kwargs) -> Dict[str, Any]:
        """
        Process text file based on operation

        Args:
            operation: Type of operation to perform
            file_path: Path to file
            pattern: Search pattern (if applicable)
            case_sensitive: Case sensitivity for searches

        Returns:
            Dict with success status and results
        """
        try:
            # Validate file exists
            if not os.path.exists(file_path):
                return {
                    "success": False,
                    "error": f"File does not exist: {file_path}",
                    "data": None
                }

            if not os.path.isfile(file_path):
                return {
                    "success": False,
                    "error": f"Path is not a file: {file_path}",
                    "data": None
                }

            operation = operation.lower()

            # Route to appropriate operation
            if operation == "search":
                return self._search_pattern(file_path, pattern, case_sensitive)
            elif operation == "count":
                return self._count_occurrences(file_path, pattern, case_sensitive)
            elif operation == "extract":
                return self._extract_lines(file_path, pattern, case_sensitive)
            elif operation == "summary":
                return self._file_summary(file_path)
            else:
                return {
                    "success": False,
                    "error": f"Unknown operation: {operation}. Valid operations: search, count, extract, summary",
                    "data": None
                }

        except Exception as e:
            return {
                "success": False,
                "error": f"Text processing failed: {str(e)}",
                "data": None
            }

    def _search_pattern(self, file_path: str, pattern: str, case_sensitive: str) -> Dict[str, Any]:
        """Search for pattern in file and return if found"""
        if not pattern:
            return {
                "success": False,
                "error": "Pattern is required for search operation",
                "data": None
            }

        try:
            grep_cmd = ["grep"]
            if case_sensitive.lower() == "no":
                grep_cmd.append("-i")

            grep_cmd.extend(["-q", pattern, file_path])

            result = subprocess.run(
                grep_cmd,
                timeout=10
            )

            found = result.returncode == 0

            return {
                "success": True,
                "data": {
                    "file": file_path,
                    "pattern": pattern,
                    "found": found,
                    "message": f"Pattern '{pattern}' {'found' if found else 'not found'} in {file_path}"
                },
                "error": None
            }

        except subprocess.TimeoutExpired:
            return {
                "success": False,
                "error": "Search timed out after 10 seconds",
                "data": None
            }

    def _count_occurrences(self, file_path: str, pattern: str, case_sensitive: str) -> Dict[str, Any]:
        """Count occurrences of pattern in file"""
        if not pattern:
            return {
                "success": False,
                "error": "Pattern is required for count operation",
                "data": None
            }

        try:
            grep_cmd = ["grep"]
            if case_sensitive.lower() == "no":
                grep_cmd.append("-i")

            grep_cmd.extend(["-o", pattern, file_path])

            result = subprocess.run(
                grep_cmd,
                capture_output=True,
                text=True,
                timeout=10
            )

            # Count lines in output
            if result.stdout:
                count = len(result.stdout.strip().split('\n'))
            else:
                count = 0

            return {
                "success": True,
                "data": {
                    "file": file_path,
                    "pattern": pattern,
                    "count": count,
                    "message": f"Found {count} occurrences of '{pattern}' in {file_path}"
                },
                "error": None
            }

        except subprocess.TimeoutExpired:
            return {
                "success": False,
                "error": "Count operation timed out after 10 seconds",
                "data": None
            }

    def _extract_lines(self, file_path: str, pattern: str, case_sensitive: str) -> Dict[str, Any]:
        """Extract lines matching pattern"""
        if not pattern:
            return {
                "success": False,
                "error": "Pattern is required for extract operation",
                "data": None
            }

        try:
            grep_cmd = ["grep"]
            if case_sensitive.lower() == "no":
                grep_cmd.append("-i")

            grep_cmd.extend(["-n", pattern, file_path])  # -n shows line numbers

            result = subprocess.run(
                grep_cmd,
                capture_output=True,
                text=True,
                timeout=10
            )

            if result.returncode == 0:
                lines = result.stdout.strip().split('\n')
                # Limit to first 50 lines to avoid overwhelming output
                lines = lines[:50]

                return {
                    "success": True,
                    "data": {
                        "file": file_path,
                        "pattern": pattern,
                        "matching_lines": lines,
                        "count": len(lines),
                        "truncated": len(result.stdout.strip().split('\n')) > 50
                    },
                    "error": None
                }
            else:
                return {
                    "success": True,
                    "data": {
                        "file": file_path,
                        "pattern": pattern,
                        "matching_lines": [],
                        "count": 0,
                        "truncated": False
                    },
                    "error": None
                }

        except subprocess.TimeoutExpired:
            return {
                "success": False,
                "error": "Extract operation timed out after 10 seconds",
                "data": None
            }

    def _file_summary(self, file_path: str) -> Dict[str, Any]:
        """Generate summary statistics for file"""
        try:
            # Get file size
            size_bytes = os.path.getsize(file_path)
            size_kb = size_bytes / 1024
            size_mb = size_kb / 1024

            # Count lines
            wc_result = subprocess.run(
                ["wc", "-l", file_path],
                capture_output=True,
                text=True,
                timeout=10
            )

            line_count = 0
            if wc_result.returncode == 0:
                line_count = int(wc_result.stdout.split()[0])

            # Count words
            wc_words = subprocess.run(
                ["wc", "-w", file_path],
                capture_output=True,
                text=True,
                timeout=10
            )

            word_count = 0
            if wc_words.returncode == 0:
                word_count = int(wc_words.stdout.split()[0])

            # Get file type hint from content
            file_result = subprocess.run(
                ["file", "-b", file_path],
                capture_output=True,
                text=True,
                timeout=5
            )

            file_type = file_result.stdout.strip() if file_result.returncode == 0 else "Unknown"

            # Size format selection
            if size_mb > 1:
                size_str = f"{size_mb:.2f} MB"
            elif size_kb > 1:
                size_str = f"{size_kb:.2f} KB"
            else:
                size_str = f"{size_bytes} bytes"

            return {
                "success": True,
                "data": {
                    "file": file_path,
                    "size": size_str,
                    "size_bytes": size_bytes,
                    "line_count": line_count,
                    "word_count": word_count,
                    "file_type": file_type,
                    "summary": f"{os.path.basename(file_path)}: {size_str}, {line_count} lines, {word_count} words"
                },
                "error": None
            }

        except subprocess.TimeoutExpired:
            return {
                "success": False,
                "error": "Summary operation timed out",
                "data": None
            }
        except Exception as e:
            return {
                "success": False,
                "error": f"Failed to generate summary: {str(e)}",
                "data": None
            }
