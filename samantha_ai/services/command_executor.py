"""Command execution service"""
from typing import Dict, Any, Optional, Callable
from samantha_ai.executor.executor import execute_command, get_confirmation


class CommandExecutor:
    """Service for executing commands with safety checks"""

    def __init__(
        self,
        samantha_speak_fn: Callable[[str], None],
        print_command_box_fn: Callable[[str], None],
        print_success_fn: Callable[[], None],
        print_fail_fn: Callable[[], None]
    ):
        """
        Initialize command executor

        Args:
            samantha_speak_fn: Function for Samantha to speak
            print_command_box_fn: Function to print command in box
            print_success_fn: Function to print success message
            print_fail_fn: Function to print failure message
        """
        self.samantha_speak = samantha_speak_fn
        self.print_command_box = print_command_box_fn
        self.print_success = print_success_fn
        self.print_fail = print_fail_fn

    def execute_analyze_command(self, cmd_obj: Dict[str, Any]) -> Optional[Dict[str, str]]:
        """
        Execute an analyze command

        Args:
            cmd_obj: Command object from AI response

        Returns:
            Next message for conversation or None if no valid command
        """
        if not cmd_obj or not cmd_obj.get("command"):
            self.samantha_speak("I wanted to check something, but I got confused. Let's start over.")
            return None

        command = cmd_obj.get("command")
        explanation = cmd_obj.get("explanation")

        if explanation:
            self.samantha_speak(explanation)

        self.print_command_box(command)
        success, output = execute_command(command)

        if output:
            print(output.rstrip())

        if success:
            self.print_success()
            return {"role": "user", "content": f"[Output of '{command}']:\n{output}"}
        else:
            self.print_fail()
            self.samantha_speak("That command failed... Let me rethink...")
            return {"role": "user", "content": f"[The command '{command}' failed with this error]:\n{output}"}

    def execute_commands(self, commands: list) -> tuple[bool, Optional[Dict[str, str]]]:
        """
        Execute a list of commands

        Args:
            commands: List of command objects from AI response

        Returns:
            Tuple of (all_succeeded, next_message)
        """
        if not commands:
            return True, None

        for cmd_obj in commands:
            command = cmd_obj.get("command")
            explanation = cmd_obj.get("explanation")
            is_dangerous = cmd_obj.get("dangerous", False)

            if not command:
                continue

            success = False
            output = ""

            if is_dangerous:
                self.print_command_box(command)
                if get_confirmation(explanation):
                    success, output = execute_command(command)
                else:
                    self.samantha_speak("Execution cancelled.")
                    return False, None
            else:
                if explanation:
                    self.samantha_speak(explanation)
                self.print_command_box(command)
                success, output = execute_command(command)

            if output:
                print(output.rstrip())

            if success:
                self.print_success()
            else:
                self.print_fail()
                print()
                self.samantha_speak("It seems there was a problem. Let me rethink...")
                next_message = {"role": "user", "content": f"[The command '{command}' failed with this error]:\n{output}"}
                return False, next_message

        return True, None
