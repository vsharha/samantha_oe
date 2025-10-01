"""Safety checks for commands"""
import subprocess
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
