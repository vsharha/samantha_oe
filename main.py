<<<<<<< Updated upstream
from samantha_ai.ai.request_openai import request_ai

print(request_ai("", "Write a limerick about computers"))
=======
from pathlib import Path
import time
import readline
from samantha_ai.ai.prompts import get_system_prompt
from samantha_ai.ai.request_cerebras import request_cerebras
from samantha_ai.executor.executor import execute_command, get_confirmation

def stream_output(text, delay=0.03):
    """Prints text word by word with a delay."""
    for word in text.split():
        print(word, end=' ', flush=True)
        time.sleep(delay)
    print()

def print_command_box(command):
    """Prints a command in a box."""
    top = "┌" + "─" * (len(command) + 2) + "┐"
    middle = "│ " + command + " │"
    bottom = "└" + "─" * (len(command) + 2) + "┘"
    print(top)
    print(middle)
    print(bottom)

def print_success():
    """Prints a success message."""
    print("✔ Success")

def print_fail():
    """Prints a failure message."""
    print("⨉ Fail")

def main():
    """Main conversational loop to interact with Samantha."""
    print("Samantha is online. How can I help you? (type 'exit' to quit)")
    
    conversation_history = ""
    # This will hold the user's request or the output of an analysis command
    next_prompt_content = ""

    while True:
        if not next_prompt_content:
            try:
                print()
                user_input = input("> ")
                print()
                if user_input.lower() == 'exit':
                    print("Goodbye!")
                    break
                if not user_input:
                    continue
                next_prompt_content = f"User: {user_input}"
            except EOFError:
                print("\nGoodbye!")
                break

        current_dir = Path.cwd()
        system_prompt, user_text_template = get_system_prompt(str(current_dir))
        
        full_prompt = user_text_template + conversation_history + "\n" + next_prompt_content

        ai_response = request_cerebras(system_prompt, full_prompt)
        conversation_turn = ai_response.get("conversation_turn", {})
        summary = conversation_turn.get("summary_explanation")

        if summary:
            stream_output(f"Samantha: {summary}")

        action_type = ai_response.get("action_type", "execute")

        if action_type == "analyze":
            cmd_obj = ai_response.get("command")
            if not cmd_obj or not cmd_obj.get("command"):
                stream_output("Samantha: I wanted to check something, but I got confused. Let's start over.")
                next_prompt_content = ""
                continue

            command = cmd_obj.get("command")
            explanation = cmd_obj.get("explanation")
            if explanation:
                stream_output(f"Samantha: {explanation}")

            print_command_box(command)
            success, output = execute_command(command)
            print(output)

            if success:
                print_success()
                # The command output becomes the prompt for the next turn
                conversation_history += f"\n{next_prompt_content}"
                next_prompt_content = f"[Output of '{command}']:\n{output}"
            else:
                print_fail()
                stream_output("Samantha: That command didn't work as expected. Let's try a different approach.")
                next_prompt_content = ""
            continue # Immediately loop to feed the output back to the AI

        elif action_type == "execute":
            commands = ai_response.get("commands", [])
            if not commands and not summary:
                stream_output("Samantha: I thought about what to do, but didn't come up with any commands. How else can I help?")

            for cmd_obj in commands:
                command = cmd_obj.get("command")
                explanation = cmd_obj.get("explanation")
                is_dangerous = cmd_obj.get("dangerous", False)

                if not command:
                    continue

                if is_dangerous:
                    print_command_box(command)
                    if get_confirmation(explanation):
                        success, output = execute_command(command)
                        print(output)
                        if success:
                            print_success()
                        else:
                            print_fail()
                            stream_output("Samantha: It looks like that didn't work as expected.")
                    else:
                        stream_output("Execution cancelled.")
                else:
                    if explanation:
                        stream_output(f"Samantha: {explanation}")
                    print_command_box(command)
                    success, output = execute_command(command)
                    print(output)
                    if success:
                        print_success()
                    else:
                        print_fail()
                        stream_output("Samantha: It seems there was a problem with that command.")

            # End of turn, wait for new user input
            follow_up = conversation_turn.get("follow_up_prompt")
            if follow_up:
                stream_output(f"Samantha: {follow_up}")
                conversation_history += f"\n{next_prompt_content}\nSamantha: {follow_up}"
            else:
                stream_output("How can I help you next?")
            next_prompt_content = ""


if __name__ == "__main__":
    main()
>>>>>>> Stashed changes
