"""System information tool for monitoring and proactive suggestions"""
import subprocess
import os
from typing import Dict, Any
from samantha_ai.tools.base import Tool


class SystemInfoTool(Tool):
    """Get system information like disk usage, memory, and running processes"""

    def get_name(self) -> str:
        return "get_system_info"

    def get_description(self) -> str:
        return "Get system information including disk usage, memory usage, CPU info, and running processes. Use this to understand system state and provide proactive suggestions."

    def get_parameters(self) -> Dict[str, Any]:
        return {
            "info_type": {
                "type": "string",
                "description": "Type of info to retrieve: 'disk', 'memory', 'cpu', 'processes', or 'all'",
                "default": "all",
                "required": False
            },
            "path": {
                "type": "string",
                "description": "For 'disk' type: specific path to check (defaults to current directory)",
                "required": False
            }
        }

    def execute(self, info_type: str = "all", path: str = None, **kwargs) -> Dict[str, Any]:
        """
        Get system information

        Args:
            info_type: Type of information to retrieve
            path: Path for disk usage check

        Returns:
            Dict with success status and system information
        """
        try:
            result_data = {}
            info_type = info_type.lower()

            # Get disk usage
            if info_type in ["disk", "all"]:
                disk_info = self._get_disk_usage(path)
                if disk_info:
                    result_data["disk"] = disk_info

            # Get memory usage
            if info_type in ["memory", "all"]:
                memory_info = self._get_memory_usage()
                if memory_info:
                    result_data["memory"] = memory_info

            # Get CPU info
            if info_type in ["cpu", "all"]:
                cpu_info = self._get_cpu_info()
                if cpu_info:
                    result_data["cpu"] = cpu_info

            # Get process info
            if info_type in ["processes", "all"]:
                process_info = self._get_process_info()
                if process_info:
                    result_data["processes"] = process_info

            # Generate suggestions based on system state
            suggestions = self._generate_suggestions(result_data)

            return {
                "success": True,
                "data": {
                    **result_data,
                    "suggestions": suggestions
                },
                "error": None
            }

        except Exception as e:
            return {
                "success": False,
                "error": f"Failed to get system info: {str(e)}",
                "data": None
            }

    def _get_disk_usage(self, path: str = None) -> Dict[str, Any]:
        """Get disk usage information"""
        try:
            target_path = path or os.getcwd()

            # Use df to get disk usage
            result = subprocess.run(
                ["df", "-h", target_path],
                capture_output=True,
                text=True,
                timeout=5
            )

            if result.returncode != 0:
                return None

            lines = result.stdout.strip().split('\n')
            if len(lines) < 2:
                return None

            # Parse df output
            parts = lines[1].split()
            if len(parts) >= 5:
                return {
                    "filesystem": parts[0],
                    "total": parts[1],
                    "used": parts[2],
                    "available": parts[3],
                    "use_percent": parts[4],
                    "mounted_on": parts[5] if len(parts) > 5 else target_path
                }

        except Exception:
            pass

        return None

    def _get_memory_usage(self) -> Dict[str, Any]:
        """Get memory usage information"""
        try:
            # Use free command
            result = subprocess.run(
                ["free", "-h"],
                capture_output=True,
                text=True,
                timeout=5
            )

            if result.returncode != 0:
                return None

            lines = result.stdout.strip().split('\n')
            if len(lines) < 2:
                return None

            # Parse memory line
            mem_line = lines[1].split()
            if len(mem_line) >= 7:
                return {
                    "total": mem_line[1],
                    "used": mem_line[2],
                    "free": mem_line[3],
                    "shared": mem_line[4],
                    "cache": mem_line[5],
                    "available": mem_line[6]
                }

        except Exception:
            pass

        return None

    def _get_cpu_info(self) -> Dict[str, Any]:
        """Get CPU information"""
        try:
            cpu_info = {}

            # Get CPU model
            with open("/proc/cpuinfo", "r") as f:
                for line in f:
                    if line.startswith("model name"):
                        cpu_info["model"] = line.split(":")[1].strip()
                        break

            # Get CPU count
            result = subprocess.run(
                ["nproc"],
                capture_output=True,
                text=True,
                timeout=5
            )

            if result.returncode == 0:
                cpu_info["cores"] = result.stdout.strip()

            # Get load average
            with open("/proc/loadavg", "r") as f:
                loads = f.read().split()[:3]
                cpu_info["load_average"] = {
                    "1min": loads[0],
                    "5min": loads[1],
                    "15min": loads[2]
                }

            return cpu_info if cpu_info else None

        except Exception:
            pass

        return None

    def _get_process_info(self) -> Dict[str, Any]:
        """Get process information"""
        try:
            # Get process count
            result = subprocess.run(
                ["ps", "aux"],
                capture_output=True,
                text=True,
                timeout=5
            )

            if result.returncode != 0:
                return None

            lines = result.stdout.strip().split('\n')
            total_processes = len(lines) - 1  # Exclude header

            # Get top 5 CPU consumers
            top_result = subprocess.run(
                ["ps", "aux", "--sort=-%cpu"],
                capture_output=True,
                text=True,
                timeout=5
            )

            top_processes = []
            if top_result.returncode == 0:
                top_lines = top_result.stdout.strip().split('\n')[1:6]  # Skip header, get top 5
                for line in top_lines:
                    parts = line.split(None, 10)
                    if len(parts) >= 11:
                        top_processes.append({
                            "user": parts[0],
                            "cpu_percent": parts[2],
                            "mem_percent": parts[3],
                            "command": parts[10][:50]  # Truncate long commands
                        })

            return {
                "total_processes": total_processes,
                "top_cpu_processes": top_processes
            }

        except Exception:
            pass

        return None

    def _generate_suggestions(self, data: Dict[str, Any]) -> list:
        """Generate proactive suggestions based on system state"""
        suggestions = []

        # Check disk usage
        if "disk" in data:
            usage_str = data["disk"].get("use_percent", "0%")
            usage = int(usage_str.rstrip('%'))
            if usage > 90:
                suggestions.append(f"⚠️ Disk usage is high ({usage}%). Consider cleaning up old files or moving large files to external storage.")
            elif usage > 80:
                suggestions.append(f"Disk usage is at {usage}%. You might want to review and clean up unnecessary files soon.")

        # Check memory usage
        if "memory" in data:
            # Memory info is in human-readable format (e.g., "7.5G")
            # Simple heuristic: if available memory is very low
            available = data["memory"].get("available", "")
            if "M" in available and available.replace("Mi", "").replace("M", "").replace(".", "").isdigit():
                # If available memory is in megabytes (not gigabytes), it might be low
                suggestions.append("Memory usage seems high. Consider closing unused applications.")

        # Check CPU load
        if "cpu" in data and "load_average" in data["cpu"]:
            cores = int(data["cpu"].get("cores", 1))
            load_1min = float(data["cpu"]["load_average"]["1min"])
            if load_1min > cores * 1.5:
                suggestions.append(f"CPU load is high ({load_1min} on {cores} cores). System might be slow.")

        # Check process count
        if "processes" in data:
            proc_count = data["processes"].get("total_processes", 0)
            if proc_count > 300:
                suggestions.append(f"You have {proc_count} running processes. Consider closing unused applications to improve performance.")

        if not suggestions:
            suggestions.append("System is running smoothly! 🚀")

        return suggestions
