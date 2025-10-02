"""Safety checks for commands"""
import subprocess
import os
import re
from pathlib import Path

DANGEROUS_COMMANDS = ["rm", "rmdir", "del", "dd", "mkfs", "format", ">"]

def is_dangerous(command: str) -> bool:
    """Check if command contains dangerous operations"""
    command_lower = command.lower()

    for dangerous_keyword in DANGEROUS_COMMANDS:
        if dangerous_keyword in command_lower:
            return True

    return False


def get_confirmation(explanation: str) -> bool:
    """Ask user for confirmation"""
    print(f"\n⚠️  Warning: {explanation}")
    response = input("Continue? [y/N]: ").strip().lower()
    return response in ['y', 'yes']


def execute_command(command: str, working_dir: str = None) -> tuple:
    # Check if this is a cd command
    cd_match = re.match(r'^\s*cd\s+(.+)\s*$', command.strip())
    if cd_match:
        target_dir = cd_match.group(1).strip()
        # Remove quotes if present
        target_dir = target_dir.strip('"').strip("'")

        # Expand ~ to home directory
        if target_dir.startswith('~'):
            target_dir = os.path.expanduser(target_dir)

        # Handle relative paths
        if not os.path.isabs(target_dir):
            target_dir = os.path.join(os.getcwd(), target_dir)

        # Normalize the path
        target_dir = os.path.normpath(target_dir)

        try:
            # Check if directory exists
            if not os.path.exists(target_dir):
                return False, f"cd: {target_dir}: No such file or directory"

            if not os.path.isdir(target_dir):
                return False, f"cd: {target_dir}: Not a directory"

            # Change the actual working directory
            os.chdir(target_dir)
            return True, f"Changed directory to: {os.getcwd()}"
        except PermissionError:
            return False, f"cd: {target_dir}: Permission denied"
        except Exception as e:
            return False, f"cd: {str(e)}"

    # For all other commands, execute normally
    try:
        result = subprocess.run(
            command,
            shell=True,
            executable='/bin/bash',
            capture_output=True,
            # text=False, # Capture raw bytes
            cwd=working_dir or str(Path.cwd()),
            timeout=30  # 30 second timeout
        )

        output = ""
        # Try to decode stdout, fallback to a message on error
        if result.stdout:
            try:
                output = result.stdout.decode('utf-8').strip()
            except UnicodeDecodeError:
                output = f"[Received {len(result.stdout)} bytes of binary content that could not be displayed as text.]"
        
        # If stdout was empty, try to decode stderr
        if not output and result.stderr:
            try:
                output = result.stderr.decode('utf-8').strip()
            except UnicodeDecodeError:
                output = f"[Received {len(result.stderr)} bytes of binary error content that could not be displayed as text.]"

        # Success if return code is 0
        success = result.returncode == 0

        return success, output

    except subprocess.TimeoutExpired:
        return False, "Command timed out after 30 seconds"
    except Exception as e:
        return False, f"Error executing command: {str(e)}"
