"""Conversation history management"""
from typing import List, Dict, Any
import json
from pathlib import Path


class ConversationManager:
    """Manages conversation history and context"""

    def __init__(self, max_history_turns: int = 10):
        """
        Initialize conversation manager

        Args:
            max_history_turns: Maximum number of conversation turns to keep
        """
        self.conversation_history: List[Dict[str, str]] = []
        self.max_history_turns = max_history_turns
        self.failure_counter = 0
        self.max_failures = 4
        self.last_user_prompt = ""

    def add_message(self, role: str, content: str) -> None:
        """
        Add a message to conversation history

        Args:
            role: Message role (user/assistant/system)
            content: Message content
        """
        message = {"role": role, "content": content}
        self.conversation_history.append(message)
        self._trim_history()

    def add_user_message(self, user_input: str) -> None:
        """Add user message and reset failure counter if new prompt"""
        if user_input != self.last_user_prompt:
            self.failure_counter = 0
            self.last_user_prompt = user_input

        self.add_message("user", user_input)

    def add_assistant_response(self, response: Dict[str, Any]) -> None:
        """Add assistant response as formatted JSON"""
        self.add_message("assistant", json.dumps(response, indent=2))

    def increment_failure(self) -> None:
        """Increment failure counter"""
        self.failure_counter += 1

    def reset_failures(self) -> None:
        """Reset failure counter"""
        self.failure_counter = 0

    def is_stuck(self) -> bool:
        """Check if stuck (too many failures)"""
        return self.failure_counter >= self.max_failures

    def reset(self) -> None:
        """Reset failure state and clear last prompt"""
        self.failure_counter = 0
        self.last_user_prompt = ""

    def get_messages(self, system_message: Dict[str, str]) -> List[Dict[str, str]]:
        """
        Get messages for AI request

        Args:
            system_message: System prompt message

        Returns:
            List of messages including system prompt and history
        """
        return [system_message] + self.conversation_history

    def _trim_history(self) -> None:
        """Trim history to max turns"""
        max_messages = self.max_history_turns * 2
        if len(self.conversation_history) > max_messages:
            self.conversation_history = self.conversation_history[-max_messages:]

    def clear_history(self) -> None:
        """Clear all conversation history"""
        self.conversation_history = []

    def save_to_file(self, filepath: Path) -> None:
        """
        Save conversation history to a file

        Args:
            filepath: Path to save the conversation history
        """
        data = {
            "conversation_history": self.conversation_history,
            "last_user_prompt": self.last_user_prompt
        }

        filepath.parent.mkdir(parents=True, exist_ok=True)
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)

    def load_from_file(self, filepath: Path) -> bool:
        """
        Load conversation history from a file

        Args:
            filepath: Path to load the conversation history from

        Returns:
            True if loaded successfully, False otherwise
        """
        if not filepath.exists():
            return False

        try:
            with open(filepath, 'r') as f:
                data = json.load(f)

            self.conversation_history = data.get("conversation_history", [])
            self.last_user_prompt = data.get("last_user_prompt", "")

            # Reset failure counter on load
            self.failure_counter = 0

            return True
        except (json.JSONDecodeError, IOError):
            return False
