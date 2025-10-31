from pathlib import Path
import sys
# Important: do not remove this import
import readline

from samantha_ai.ai.client import request_ai
from samantha_ai.ai.prompts import get_system_prompt
from samantha_ai.conversation import ConversationManager
from samantha_ai.services import CommandExecutor
from samantha_ai.tools import initialize_tools, get_registry
from samantha_ai.ui import (
    Spinner,
    samantha_speak,
    print_command_box,
    print_success,
    print_fail,
    print_tool_result
)


def _format_colored_prompt(text: str, color_code: str) -> str:
    """
    Format colored text for input() prompt with proper readline markers.
    macOS uses libedit which doesn't need markers, Linux uses GNU readline which does.
    """
    # Check if we're likely using GNU readline (Linux/Docker) vs libedit (macOS)
    # GNU readline needs \001 and \002 markers to ignore ANSI codes for cursor positioning
    if sys.platform == 'darwin':
        # macOS uses libedit - just use raw ANSI codes
        return f"\033[{color_code}m{text}\033[0m"
    else:
        # Linux/Docker uses GNU readline - wrap ANSI codes with markers
        return f"\001\033[{color_code}m\002{text}\001\033[0m\002"


def main():
    """Main conversational loop to interact with Samantha."""
    print("Samantha is online. How can I help you? (type 'exit' to quit)\n")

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

    # Load conversation history from file
    conversation_file = Path.home() / ".samantha" / "conversation_history.json"
    if conversation.load_from_file(conversation_file):
        samantha_speak("Welcome back! I remember our previous conversation. How can I help you today?")
    else:
        samantha_speak("Hello! I'm ready to assist you. Start by typing a message.")

    next_message = {}
    spinner = None

    try:
        while True:
            # Get user input if no pending message
            if not next_message:
                try:
                    print()
                    current_dir_path = str(Path.cwd()).replace(str(Path.home()), "~")
                    colored_path = _format_colored_prompt(current_dir_path, "36")  # 36 = cyan
                    user_input = input(f"{colored_path} > ")
                    print()
                    if user_input.lower() == 'exit':
                        conversation.save_to_file(conversation_file)
                        print("Goodbye!")
                        break
                    if not user_input:
                        continue

                    conversation.add_user_message(user_input)
                    next_message = {"role": "user", "content": user_input}
                except EOFError:
                    conversation.save_to_file(conversation_file)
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
                ai_response = request_ai(messages)
            except Exception:
                spinner.stop()
                spinner = None
                samantha_speak("My servers are offline right now. 😴")
                exit(0)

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
                # Support both single tool (old format) and multiple tools (new format)
                tools_to_execute = []

                if "tool" in ai_response:
                    tools_to_execute = [ai_response.get("tool")]
                elif "tools" in ai_response:
                    tools_to_execute = ai_response.get("tools", [])

                if not tools_to_execute:
                    samantha_speak("I wanted to use a tool, but got confused about which one. Let me try a different approach.")
                    next_message = {}
                    continue

                # Execute all tools and collect results
                all_results = []
                all_succeeded = True
                import json

                for tool_obj in tools_to_execute:
                    tool_name = tool_obj.get("name")
                    tool_params = tool_obj.get("parameters", {})

                    if not tool_name:
                        continue

                    # Execute the tool
                    result = tool_registry.execute_tool(tool_name, **tool_params)

                    if result.get("success"):
                        data = result.get("data", {})

                        # Check if this is a tool with special display (urls or directory_structure)
                        if "urls" in data or "directory_structure" in data:
                            print_tool_result(tool_name, data)

                            # Format result text for AI
                            if "urls" in data:
                                urls = data.get("urls", [])
                                result_text = f"[Tool '{tool_name}' returned successfully]\n"
                                result_text += f"Found {len(urls)} image URLs:\n"
                                for i, url in enumerate(urls, 1):
                                    result_text += f"{i}. {url}\n"
                            else:
                                result_text = f"[Tool '{tool_name}' returned successfully]\n"
                                result_text += json.dumps(data, indent=2)
                        else:
                            result_text = f"[Tool '{tool_name}' returned successfully]\n"
                            result_text += json.dumps(data, indent=2)

                        all_results.append(result_text)
                    else:
                        all_succeeded = False
                        error_msg = result.get("error", "Unknown error")
                        all_results.append(f"[Tool '{tool_name}' failed]: {error_msg}")

                # Handle success/failure
                if all_succeeded:
                    print_success()
                    conversation.reset_failures()
                else:
                    print_fail()
                    conversation.increment_failure()

                # Combine all results and send back to AI
                combined_results = "\n\n".join(all_results)
                conversation.add_message("user", combined_results)
                next_message = {"role": "user", "content": combined_results}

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
        conversation.save_to_file(conversation_file)
        print("\n\n")
        samantha_speak("Goodbye!")
        print("\n")
    except Exception as e:
        # Handle any other exceptions
        if spinner:
            spinner.stop()
        conversation.save_to_file(conversation_file)
        print("\n\n")
        samantha_speak(f"An error occurred: {e}")
        print("\n")
        raise


if __name__ == "__main__":
    main()
