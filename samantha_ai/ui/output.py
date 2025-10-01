"""UI output utilities"""
import time
import shutil
import textwrap
import threading
import itertools
import sys


# ANSI color codes
class Colors:
    RESET = '\033[0m'
    BOLD = '\033[1m'
    DIM = '\033[2m'

    # Colors
    GREEN = '\033[92m'
    RED = '\033[91m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    YELLOW = '\033[93m'
    MAGENTA = '\033[95m'
    MAGENTA_DIM = '\033[35m'  # Fainter purple/magenta
    BLUE_DIM = '\033[34m'     # Fainter blue
    GRAY = '\033[90m'


class Spinner:
    """Animated spinner for indicating processing"""

    def __init__(self, message="Thinking...", delay=0.1):
        self.spinner = itertools.cycle(['-', '/', '|', '\\'])
        self.delay = delay
        self.busy = False
        self.spinner_visible = False
        self.message = message
        # Format the message with Samantha: prefix and color
        self.formatted_message = f"{Colors.MAGENTA_DIM}Samantha:{Colors.RESET} {message}"

    def write_next(self):
        sys.stdout.write(self.formatted_message + ' ' + next(self.spinner))
        sys.stdout.flush()
        self.spinner_visible = True

    def remove_spinner(self, cleanup=False):
        if self.spinner_visible:
            sys.stdout.write('\r')
            sys.stdout.flush()
            if cleanup:
                # Calculate length without ANSI codes for proper cleanup
                clean_length = len(f"Samantha: {self.message}") + 2
                sys.stdout.write(' ' * clean_length + '\r')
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


def stream_output(text: str, delay: float = 0.03) -> None:
    """
    Print text with streaming effect, word by word

    Args:
        text: Text to display
        delay: Delay between words in seconds
    """
    for line in text.splitlines():
        for word in line.split():
            print(word, end=' ', flush=True)
            time.sleep(delay)
        print()  # Newline after each line from the text


def samantha_speak(text: str, stream: bool = True, delay: float = 0.03) -> None:
    """
    Print Samantha's message with her name highlighted in faint purple

    Args:
        text: Message text (without "Samantha:" prefix)
        stream: If True, stream word by word; if False, print immediately
        delay: Delay between words for streaming effect
    """
    # Print "Samantha:" prefix in faint purple
    print(f"{Colors.MAGENTA_DIM}Samantha:{Colors.RESET}", end=' ', flush=True)

    if stream:
        # Stream the message word by word
        for line in text.splitlines():
            for word in line.split():
                print(word, end=' ', flush=True)
                time.sleep(delay)
            print()  # Newline after each line
    else:
        # Print immediately without streaming
        print(text)


def print_command_box(command: str) -> None:
    """
    Print a command in a colored box, respecting terminal width

    Args:
        command: Command to display
    """
    try:
        # Subtract 1 to prevent wrapping issues at the edge of the screen
        width = shutil.get_terminal_size().columns - 1
    except OSError:
        width = 79  # Fallback width

    # Width available for text inside the box
    inner_width = width - 4
    if inner_width < 1:
        print(f"{Colors.CYAN}{command}{Colors.RESET}")
        return

    wrapped_lines = textwrap.wrap(
        command,
        width=inner_width,
        replace_whitespace=False,
        drop_whitespace=False
    )
    if not wrapped_lines:
        wrapped_lines.append('')  # Ensure at least one line for an empty box

    width = min(inner_width, len(command))

    # Top and bottom borders span the full width
    top_bottom = "─" * (width + 2)
    print(f"{Colors.DIM}┌{top_bottom}┐{Colors.RESET}")

    for line in wrapped_lines:
        print(f"{Colors.DIM}│{Colors.RESET} {Colors.CYAN}{line.ljust(width)}{Colors.RESET} {Colors.DIM}│{Colors.RESET}")

    print(f"{Colors.DIM}└{top_bottom}┘{Colors.RESET}")


def print_success() -> None:
    """Print a success message"""
    print(f"{Colors.GREEN}✔ Success{Colors.RESET}")


def print_fail() -> None:
    """Print a failure message"""
    print(f"{Colors.RED}✗ Failed{Colors.RESET}")


def print_tool_result(tool_name: str, urls: list) -> None:
    """
    Print tool results in a formatted way

    Args:
        tool_name: Name of the tool that was executed
        urls: List of URLs returned by the tool
    """
    print(f"\n{Colors.BLUE_DIM}📦 {tool_name}{Colors.RESET}")
    print(f"{Colors.DIM}{'─' * 60}{Colors.RESET}")
    print(f"{Colors.GREEN}Found {len(urls)} image(s):{Colors.RESET}\n")

    for i, url in enumerate(urls, 1):
        # Shorten long URLs for display
        filename = url.split('/')[-1]
        if len(filename) > 50:
            filename = filename[:47] + "..."
        print(f"  {Colors.DIM}{i}.{Colors.RESET} {Colors.CYAN}{filename}{Colors.RESET}")

    print(f"{Colors.DIM}{'─' * 60}{Colors.RESET}\n")
