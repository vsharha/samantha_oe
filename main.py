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

from samantha_ai.ai.client import parse_ai_response
import json

def main():
    """Main conversational loop to interact with Samantha."""
    print("Samantha is online. How can I help you? (type 'exit' to quit)")
    
    conversation_history = []
    MAX_HISTORY_TURNS = 10
    
    failure_counter = 0
    MAX_FAILURES = 4
    last_user_prompt = ""

    next_message = {}

    while True:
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
                
                if user_input != last_user_prompt:
                    failure_counter = 0
                    last_user_prompt = user_input

                next_message = {"role": "user", "content": user_input}
            except EOFError:
                print("\nGoodbye!")
                break

        if failure_counter >= MAX_FAILURES:
            stream_output("Samantha: I've tried a few different ways, but I seem to be stuck. I'm sorry about that. Let's try something new.")
            failure_counter = 0
            next_message = {}
            last_user_prompt = ""
            continue

        current_dir = Path.cwd()
        system_prompt_content, _ = get_system_prompt(str(current_dir))
        system_message = {"role": "system", "content": system_prompt_content}

        conversation_history.append(next_message)

        if len(conversation_history) > MAX_HISTORY_TURNS * 2:
            conversation_history = conversation_history[-(MAX_HISTORY_TURNS * 2):]

        messages = [system_message] + conversation_history

        # print("\n─────────────────── DEBUG: CONVERSATION HISTORY ───────────────────")
        # print(json.dumps(conversation_history, indent=2))
        # print("─────────────────────────────────────────────────────────────\n")

        spinner = Spinner("Samantha: Thinking...")
        spinner.start()
        ai_response = request_cerebras(messages)
        spinner.stop()

        conversation_history.append({"role": "assistant", "content": json.dumps(ai_response, indent=2)})

        conversation_turn = ai_response.get("conversation_turn", {})
        summary = conversation_turn.get("summary_explanation")

        if summary:
            stream_output(f"Samantha: {summary}")

        action_type = ai_response.get("action_type", "execute")

        if action_type == "analyze":
            cmd_obj = ai_response.get("command")
            if not cmd_obj or not cmd_obj.get("command"):
                stream_output("Samantha: I wanted to check something, but I got confused. Let's start over.")
                next_message = {}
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
                failure_counter = 0
                next_message = {"role": "user", "content": f"[Output of '{command}']:\n{output}"}
            else:
                print_fail()
                failure_counter += 1
                stream_output(f"Samantha: That command failed... Let me rethink...")
                next_message = {"role": "user", "content": f"[The command '{command}' failed with this error]:\n{output}"}
            continue

        elif action_type == "execute":
            commands = ai_response.get("commands", [])
            if not commands and not summary:
                stream_output("Samantha: I thought about what to do, but didn't come up with any commands. How else can I help?")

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
                        next_message = {}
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
                    failure_counter += 1
                    stream_output(f"\nSamantha: It seems there was a problem. Let me rethink...")
                    next_message = {"role": "user", "content": f"[The command '{command}' failed with this error]:\n{output}"}
                    all_succeeded = False
                    break

            if all_succeeded:
                failure_counter = 0
                follow_up = conversation_turn.get("follow_up_prompt")
                if follow_up:
                    stream_output(f"\n\nSamantha: {follow_up}")
                else:
                    stream_output("How can I help you next?")
                next_message = {}
            else:
                continue
if __name__ == "__main__":
    main()