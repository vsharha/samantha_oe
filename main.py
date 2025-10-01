from pathlib import Path
import time
import shutil
import textwrap
import readline
import threading
import itertools
import sys
from samantha_ai.ai.prompts import get_system_prompt
from samantha_ai.ai.request_cerebras import request_cerebras
from samantha_ai.executor.executor import execute_command, get_confirmation

class Spinner:
    def __init__(self, message="Thinking...", delay=0.1):
        self.spinner = itertools.cycle(['-', '/', '|', '\\'])
        self.delay = delay
        self.busy = False
        self.spinner_visible = False
        self.message = message

    def write_next(self):
        sys.stdout.write(self.message + ' ' + next(self.spinner))
        sys.stdout.flush()
        self.spinner_visible = True

    def remove_spinner(self, cleanup=False):
        if self.spinner_visible:
            sys.stdout.write('\r')
            sys.stdout.flush()
            if cleanup:
                sys.stdout.write(' ' * (len(self.message) + 2) + '\r')
                sys.stdout.flush()
            self.spinner_visible = False

    def spinner_task(self):
        while self.busy:
            self.write_next()
            time.sleep(self.delay)
            self.remove_spinner()

    def start(self):
        self.busy = True
        threading.Thread(target=self.spinner_task).start()

    def stop(self):
        self.busy = False
        time.sleep(self.delay)
        self.remove_spinner(cleanup=True)

def stream_output(text, delay=0.03):
    """Prints text, handling newlines and streaming word by word."""
    for line in text.splitlines():
        for word in line.split():
            print(word, end=' ', flush=True)
            time.sleep(delay)
        print() # Newline after each line from the text

def print_command_box(command):
    """Prints a command in a box, respecting terminal width."""
    try:
        # Subtract 1 to prevent wrapping issues at the edge of the screen
        width = shutil.get_terminal_size().columns - 1
    except OSError:
        width = 79  # Fallback width

    # Width available for text inside the box
    inner_width = width - 4
    if inner_width < 1:
        print(command)  # Not enough space for a box, just print the command
        return

    wrapped_lines = textwrap.wrap(command, width=inner_width, replace_whitespace=False, drop_whitespace=False)
    if not wrapped_lines:
        wrapped_lines.append('') # Ensure at least one line for an empty box

    width = min(inner_width, len(command))

    # Top and bottom borders span the full width
    top_bottom = "─" * (width + 2)
    print(f"┌{top_bottom}┐")

    for line in wrapped_lines:
        print(f"│ {line.ljust(width)} │")

    print(f"└{top_bottom}┘")

def print_success():
    """Prints a success message."""
    print("✔ Success")

def print_fail():
    """Prints a failure message."""
    print("⨉ Fail")

def main():
    """Main conversational loop to interact with Samantha."""
    print("Samantha is online. How can I help you? (type 'exit' to quit)")
    
    # Use a list to store history turns, implementing a sliding window
    conversation_history = []
    MAX_HISTORY_TURNS = 10
    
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
        
        # Manage history size
        if len(conversation_history) > MAX_HISTORY_TURNS:
            conversation_history = conversation_history[-MAX_HISTORY_TURNS:]
        history_string = "\n".join(conversation_history)

        full_prompt = user_text_template + history_string + "\n" + next_prompt_content

        spinner = Spinner("Samantha: Thinking...")
        spinner.start()
        ai_response = request_cerebras(system_prompt, full_prompt)
        spinner.stop()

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
            if output:
                print(output.rstrip())

            if success:
                print_success()
                # The command output becomes the prompt for the next turn
                conversation_history.append(next_prompt_content)
                next_prompt_content = f"[Output of '{command}']:\n{output}"
            else:
                print_fail()
                stream_output(f"Samantha: That command failed with the following error:\n{output}\nLet's try a different approach.")
                # On failure, we clear the prompt and wait for new user input, but the failed attempt is in history.
                conversation_history.append(next_prompt_content)
                next_prompt_content = ""
            continue # Immediately loop to feed the output back to the AI or wait for user

        elif action_type == "execute":
            commands = ai_response.get("commands", [])
            if not commands and not summary:
                stream_output("Samantha: I thought about what to do, but didn't come up with any commands. How else can I help?")

            original_prompt = next_prompt_content
            all_succeeded = True

            for cmd_obj in commands:
                command = cmd_obj.get("command")
                explanation = cmd_obj.get("explanation")
                is_dangerous = cmd_obj.get("dangerous", False)

                if not command:
                    continue

                success = False
                output = ""

                if is_dangerous:
                    print_command_box(command)
                    if get_confirmation(explanation):
                        success, output = execute_command(command)
                    else:
                        stream_output("Execution cancelled.")
                        next_prompt_content = "" # Clear context on cancellation
                        all_succeeded = False
                        break 
                else:
                    if explanation:
                        stream_output(f"Samantha: {explanation}\n")
                    print_command_box(command)
                    success, output = execute_command(command)

                if output:
                    print(output.rstrip())

                if success:
                    print_success()
                else:
                    print_fail()
                    stream_output(f"\nSamantha: It seems there was a problem. Let me rethink...")
                    conversation_history.append(original_prompt)
                    next_prompt_content = f"[The command '{command}' failed with this error]:\n{output}"
                    all_succeeded = False
                    break

            if all_succeeded:
                follow_up = conversation_turn.get("follow_up_prompt")
                turn_summary = original_prompt
                if follow_up:
                    turn_summary += f"\nSamantha: {follow_up}"
                conversation_history.append(turn_summary)
                
                if follow_up:
                    stream_output(f"\n\nSamantha: {follow_up}")
                else:
                    stream_output("How can I help you next?")
                next_prompt_content = ""
            else:
                continue

if __name__ == "__main__":
    main()