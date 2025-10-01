import os
from pathlib import Path
# Important: do not remove this import
import readline
from samantha_ai.ai.prompts import get_system_prompt
from samantha_ai.ai.request_gemini import request_gemini
from samantha_ai.conversation import ConversationManager
from samantha_ai.services import CommandExecutor
from samantha_ai.tools import initialize_tools, get_registry
from samantha_ai.ui import (
    Spinner,
    stream_output,
    samantha_speak,
    print_command_box,
    print_success,
    print_fail,
    print_tool_result
)
from samantha_ai.ui.output import Colors


def main():
    """Main conversational loop to interact with Samantha."""
    print("Samantha is online. How can I help you? (type 'exit' to quit)")

    # Initialize tools
    initialize_tools()
    tool_registry = get_registry()

    # Initialize managers and services
    conversation = ConversationManager(max_history_turns=10)
    executor = CommandExecutor(
        samantha_speak_fn=samantha_speak,
        print_command_box_fn=print_command_box,
        print_success_fn=print_success,
        print_fail_fn=print_fail
    )

    next_message = {}
    spinner = None

    try:
        while True:
            # Get user input if no pending message
            if not next_message:
                try:
                    print()
                    user_input = input("> ")
                    print()
                    if user_input.lower() == 'exit':
                        print("Goodbye!")
                        break
                    if not user_input:
                        continue

                    conversation.add_user_message(user_input)
                    next_message = {"role": "user", "content": user_input}
                except EOFError:
                    print("\nGoodbye!")
                    break

            # Check if stuck in failure loop
            if conversation.is_stuck():
                samantha_speak("I've tried a few different ways, but I seem to be stuck. I'm sorry about that. Let's try something new.")
                conversation.reset()
                next_message = {}
                continue

            # Get system prompt with current context
            current_dir = Path.cwd()
            system_prompt_content, _ = get_system_prompt(str(current_dir))
            system_message = {"role": "system", "content": system_prompt_content}

            # Build messages for AI request
            messages = conversation.get_messages(system_message)

            # Request AI response
            spinner = Spinner("Thinking...")
            spinner.start()
            try:
                ai_response = request_gemini(messages)
            finally:
                spinner.stop()
                spinner = None

            # Add response to conversation history
            conversation.add_assistant_response(ai_response)

            # Extract conversation turn info
            conversation_turn = ai_response.get("conversation_turn", {})
            summary = conversation_turn.get("summary_explanation")

            if summary:
                samantha_speak(summary)

            action_type = ai_response.get("action_type", "execute")

            # Handle analyze action
            if action_type == "analyze":
                cmd_obj = ai_response.get("command")
                result_message = executor.execute_analyze_command(cmd_obj)

                if result_message is None:
                    next_message = {}
                    continue

                if "failed" in result_message.get("content", ""):
                    conversation.increment_failure()
                else:
                    conversation.reset_failures()

                next_message = result_message
                continue

            # Handle tool_call action
            elif action_type == "tool_call":
                tool_obj = ai_response.get("tool", {})
                tool_name = tool_obj.get("name")
                tool_params = tool_obj.get("parameters", {})
                tool_explanation = tool_obj.get("explanation", "")

                if not tool_name:
                    samantha_speak("I wanted to use a tool, but got confused about which one. Let me try a different approach.")
                    next_message = {}
                    continue

                # Execute the tool
                result = tool_registry.execute_tool(tool_name, **tool_params)

                if result.get("success"):
                    print_success()
                    conversation.reset_failures()

                    # Format tool result for AI and user
                    data = result.get("data", {})

                    # Check if this is an image tool (has urls key)
                    if "urls" in data:
                        urls = data.get("urls", [])
                        # Pretty print for user
                        print_tool_result(tool_name, urls)

                        # Format for AI (plain text)
                        result_text = f"[Tool '{tool_name}' returned successfully]\n"
                        result_text += f"Found {len(urls)} image URLs:\n"
                        for i, url in enumerate(urls, 1):
                            result_text += f"{i}. {url}\n"
                    else:
                        # For non-image tools, format data as JSON-like output
                        import json
                        print(f"\n{Colors.BLUE_DIM}📦 {tool_name} results{Colors.RESET}")
                        print(f"{Colors.DIM}{'─' * 60}{Colors.RESET}")
                        print(json.dumps(data, indent=2))
                        print(f"{Colors.DIM}{'─' * 60}{Colors.RESET}\n")

                        # Format for AI
                        result_text = f"[Tool '{tool_name}' returned successfully]\n"
                        result_text += json.dumps(data, indent=2)

                    # Add tool result to conversation history
                    conversation.add_message("user", result_text)
                    next_message = {"role": "user", "content": result_text}
                else:
                    print_fail()
                    conversation.increment_failure()
                    error_msg = result.get("error", "Unknown error")
                    samantha_speak(f"The tool failed... {error_msg}. Let me try another way.")

                    # Add error to conversation history
                    conversation.add_message("user", f"[Tool '{tool_name}' failed]: {error_msg}")
                    next_message = {"role": "user", "content": f"[Tool '{tool_name}' failed]: {error_msg}"}

                continue

            # Handle execute action
            elif action_type == "execute":
                commands = ai_response.get("commands", [])
                if not commands and not summary:
                    samantha_speak("I thought about what to do, but didn't come up with any commands. How else can I help?")

                all_succeeded, failure_message = executor.execute_commands(commands)

                if all_succeeded:
                    conversation.reset_failures()
                    follow_up = conversation_turn.get("follow_up_prompt")
                    if follow_up:
                        print("\n")
                        samantha_speak(follow_up)
                    else:
                        samantha_speak("How can I help you next?")
                    next_message = {}
                else:
                    conversation.increment_failure()
                    if failure_message:
                        next_message = failure_message
                    else:
                        next_message = {}
    except KeyboardInterrupt:
        # Handle Ctrl+C gracefully
        if spinner:
            spinner.stop()
        print("\n\nGoodbye!")
    except Exception as e:
        # Handle any other exceptions
        if spinner:
            spinner.stop()
        print(f"\n\nAn error occurred: {e}")
        raise


if __name__ == "__main__":
    main()
