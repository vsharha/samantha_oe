"""File content analysis tool for organizational intelligence"""
import subprocess
import os
from typing import Dict, Any, List
from samantha_ai.tools.base import Tool


class FileAnalyzerTool(Tool):
    """Analyze files in a directory to suggest organizational improvements"""

    def get_name(self) -> str:
        return "analyze_directory"

    def get_description(self) -> str:
        return "Analyze files in a directory to provide organizational insights. Returns statistics about file types, sizes, and suggests organizational improvements (e.g., grouping images, archiving old files)."

    def get_parameters(self) -> Dict[str, Any]:
        return {
            "path": {
                "type": "string",
                "description": "Path to directory to analyze (defaults to current directory)",
                "default": ".",
                "required": False
            },
            "depth": {
                "type": "integer",
                "description": "How many levels deep to analyze (1 = current dir only)",
                "minimum": 1,
                "maximum": 5,
                "default": 1,
                "required": False
            }
        }

    def execute(self, path: str = ".", depth: int = 1, **kwargs) -> Dict[str, Any]:
        """
        Analyze directory structure and provide organizational suggestions

        Args:
            path: Directory path to analyze
            depth: Depth of analysis

        Returns:
            Dict with success status and analysis results
        """
        try:
            # Validate path exists
            if not os.path.exists(path):
                return {
                    "success": False,
                    "error": f"Path does not exist: {path}",
                    "data": None
                }

            if not os.path.isdir(path):
                return {
                    "success": False,
                    "error": f"Path is not a directory: {path}",
                    "data": None
                }

            # Get absolute path
            abs_path = os.path.abspath(path)

            # Find files with depth limit
            find_cmd = ["find", abs_path, "-maxdepth", str(depth), "-type", "f"]
            result = subprocess.run(
                find_cmd,
                capture_output=True,
                text=True,
                timeout=15
            )

            if result.returncode != 0:
                return {
                    "success": False,
                    "error": f"Failed to list files: {result.stderr}",
                    "data": None
                }

            files = [f for f in result.stdout.strip().split('\n') if f]

            # Build directory tree structure (up to 2 levels)
            def build_tree_structure(root_path, max_depth=3, current_depth=0):
                """Build nested directory structure with file counts"""
                if current_depth >= max_depth:
                    return None

                try:
                    items = os.listdir(root_path)
                except (PermissionError, OSError):
                    return None

                structure = {
                    "directories": [],
                    "file_count": 0,
                    "file_types": {}
                }

                # Separate files and directories
                for item in sorted(items):
                    item_path = os.path.join(root_path, item)

                    if os.path.isdir(item_path):
                        # Recursively process subdirectory
                        subdir_info = build_tree_structure(item_path, max_depth, current_depth + 1)
                        if subdir_info is not None:
                            structure["directories"].append({
                                "name": item,
                                "file_count": subdir_info["file_count"],
                                "file_types": subdir_info["file_types"],
                                "subdirectories": subdir_info["directories"]
                            })
                    elif os.path.isfile(item_path):
                        # Count files
                        structure["file_count"] += 1
                        _, ext = os.path.splitext(item)
                        ext = ext.lower() if ext else "no_extension"
                        structure["file_types"][ext] = structure["file_types"].get(ext, 0) + 1

                return structure

            # Build tree structure
            tree = build_tree_structure(abs_path, max_depth=3)

            if not files:
                return {
                    "success": True,
                    "data": {
                        "path": abs_path,
                        "total_files": 0,
                        "suggestions": ["Directory is empty"]
                    },
                    "error": None
                }

            # Analyze file types and sizes
            file_types = {}
            total_size = 0
            large_files = []
            old_files = []
            recent_files = []
            duplicate_names = {}
            hidden_files = []

            import time
            current_time = time.time()

            for file_path in files:
                if not os.path.exists(file_path):
                    continue

                # Get file stats
                stat = os.stat(file_path)
                size = stat.st_size
                total_size += size
                filename = os.path.basename(file_path)

                # Track hidden files
                if filename.startswith('.') and filename != '.':
                    hidden_files.append(file_path)

                # Track duplicate names (different paths, same name)
                if filename in duplicate_names:
                    duplicate_names[filename].append(file_path)
                else:
                    duplicate_names[filename] = [file_path]

                # Track large files (> 10MB)
                if size > 10 * 1024 * 1024:
                    large_files.append({
                        "path": file_path,
                        "size_mb": round(size / (1024 * 1024), 2)
                    })

                # Track recent files (modified in last 7 days)
                age_days = (current_time - stat.st_mtime) / 86400
                if age_days <= 7:
                    recent_files.append({
                        "path": file_path,
                        "age_days": round(age_days, 1)
                    })

                # Track old files (> 180 days since modification)
                if age_days > 180:
                    old_files.append({
                        "path": file_path,
                        "age_days": int(age_days)
                    })

                # Categorize by extension
                _, ext = os.path.splitext(file_path)
                ext = ext.lower() if ext else "no_extension"

                if ext not in file_types:
                    file_types[ext] = {"count": 0, "total_size": 0}

                file_types[ext]["count"] += 1
                file_types[ext]["total_size"] += size

            # Find actual duplicates (files with same name in different locations)
            actual_duplicates = {name: paths for name, paths in duplicate_names.items() if len(paths) > 1}

            # Generate suggestions
            suggestions = []

            # Suggest organizing images
            image_exts = ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.svg', '.webp']
            image_count = sum(file_types.get(ext, {}).get("count", 0) for ext in image_exts)
            if image_count >= 5:
                suggestions.append(f"Found {image_count} image files. Consider organizing them into an 'Images' or 'Pictures' folder.")

            # Suggest organizing documents
            doc_exts = ['.pdf', '.doc', '.docx', '.txt', '.md', '.odt']
            doc_count = sum(file_types.get(ext, {}).get("count", 0) for ext in doc_exts)
            if doc_count >= 5:
                suggestions.append(f"Found {doc_count} document files. Consider organizing them into a 'Documents' folder.")

            # Suggest organizing code files
            code_exts = ['.py', '.js', '.ts', '.java', '.cpp', '.c', '.go', '.rs', '.rb', '.php']
            code_count = sum(file_types.get(ext, {}).get("count", 0) for ext in code_exts)
            if code_count >= 5:
                suggestions.append(f"Found {code_count} code files. Consider organizing them by language or project.")

            # Highlight recent activity
            if len(recent_files) >= 3:
                suggestions.append(f"Found {len(recent_files)} files modified in the last 7 days. Active directory!")

            # Suggest archiving old files
            if len(old_files) >= 5:
                suggestions.append(f"Found {len(old_files)} files older than 6 months. Consider archiving them to an 'Archive' folder.")

            # Suggest cleaning large files
            if len(large_files) >= 3:
                total_large_size = sum(f["size_mb"] for f in large_files)
                suggestions.append(f"Found {len(large_files)} large files (>10MB) taking up {total_large_size:.1f}MB. Review if they're still needed.")

            # Suggest reviewing duplicate filenames
            if len(actual_duplicates) >= 3:
                suggestions.append(f"Found {len(actual_duplicates)} duplicate filenames in different locations. Check if they need merging or renaming.")

            # Suggest cleaning hidden files
            if len(hidden_files) >= 5:
                suggestions.append(f"Found {len(hidden_files)} hidden files. Review if they're system files or clutter.")

            # Suggest organizing by type if many extensions
            if len(file_types) > 10:
                suggestions.append(f"Directory contains {len(file_types)} different file types. Consider organizing by type into subdirectories.")

            if not suggestions:
                suggestions.append("Directory is well organized! No suggestions at this time.")

            # Format file type summary
            type_summary = []
            for ext, info in sorted(file_types.items(), key=lambda x: x[1]["count"], reverse=True)[:10]:
                size_mb = info["total_size"] / (1024 * 1024)
                type_summary.append({
                    "extension": ext,
                    "count": info["count"],
                    "total_size_mb": round(size_mb, 2)
                })

            # Format directory tree for AI (text representation, max 2 levels)
            def format_tree_for_ai(directories, indent=0, max_depth=2, is_last=False, parent_prefix=""):
                """Format directory tree as text with proper nested structure"""
                if indent >= max_depth:
                    return ""

                lines = []
                total_dirs = len(directories[:20])  # Limit to 20 directories per level

                for idx, dir_info in enumerate(directories[:20]):
                    is_last_item = (idx == total_dirs - 1)

                    # Choose the appropriate tree characters
                    if is_last_item:
                        current_prefix = "└── "
                        extension_prefix = "    "
                    else:
                        current_prefix = "├── "
                        extension_prefix = "│   "

                    name = dir_info["name"]
                    file_count = dir_info["file_count"]
                    file_types = dir_info["file_types"]

                    # Format file type summary
                    type_str = ""
                    if file_types:
                        type_list = [f"{count} {ext}" for ext, count in sorted(file_types.items(), key=lambda x: x[1], reverse=True)[:3]]
                        type_str = f" ({', '.join(type_list)})"

                    lines.append(f"{parent_prefix}{current_prefix}{name}/ - {file_count} files{type_str}")

                    # Add subdirectories with proper indentation
                    subdirs = dir_info.get("subdirectories", [])
                    if subdirs and indent < max_depth - 1:
                        nested_tree = format_tree_for_ai(
                            subdirs,
                            indent + 1,
                            max_depth,
                            is_last=is_last_item,
                            parent_prefix=parent_prefix + extension_prefix
                        )
                        if nested_tree:
                            lines.append(nested_tree)

                return "\n".join(lines)

            directory_tree_text = ""
            if tree and tree["directories"]:
                directory_tree_text = format_tree_for_ai(tree["directories"], max_depth=2)

            return {
                "success": True,
                "data": {
                    "path": abs_path,
                    "directory_structure": directory_tree_text,
                    "total_files": len(files),
                    "total_size_mb": round(total_size / (1024 * 1024), 2),
                    "file_types": type_summary,
                    "large_files_count": len(large_files),
                    "old_files_count": len(old_files),
                    "recent_files_count": len(recent_files),
                    "duplicate_names_count": len(actual_duplicates),
                    "hidden_files_count": len(hidden_files),
                    "suggestions": suggestions,
                    "insights": {
                        "most_common_type": type_summary[0]["extension"] if type_summary else "none",
                        "avg_file_size_mb": round(total_size / len(files) / (1024 * 1024), 2) if files else 0,
                        "has_recent_activity": len(recent_files) > 0,
                        "needs_cleanup": len(large_files) >= 3 or len(old_files) >= 5 or len(actual_duplicates) >= 3
                    }
                },
                "error": None
            }

        except subprocess.TimeoutExpired:
            return {
                "success": False,
                "error": "Analysis timed out after 15 seconds",
                "data": None
            }
        except Exception as e:
            return {
                "success": False,
                "error": f"Unexpected error: {str(e)}",
                "data": None
            }
