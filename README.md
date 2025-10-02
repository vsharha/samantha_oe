# Samantha OS Assistant

**An intelligent, conversational terminal assistant for openEuler OS** - inspired by the AI from the movie "Her"

Samantha transforms the command-line experience by understanding natural language and translating it into powerful system commands. No more memorizing cryptic syntax—just tell Samantha what you want to do.

---

## Features

### Tier 1: Basic File Operations
- **Natural Navigation**: "Go to my documents folder", "Show me what's in here"
- **File Creation**: "Make a folder called 'Hackathon Project'"
- **File Manipulation**: Copy, move, rename files with simple commands
- **Smart Search**: Find files by name, type, or extension
- **Safety First**: Automatic confirmations for destructive operations

### Tier 2: Enhanced File Management
- **Advanced Search**: "Find all PDF documents modified last week"
- **Context Awareness**: Understands your current directory and relative paths
- **Multi-Step Operations**: Chain complex tasks in a single request
- **Robust Error Handling**: Self-correction when commands fail

### Tier 3: Advanced Intelligence
- **Content-Aware Search**: "Find files containing 'hackathon budget'"
- **Agentic Tools**: Web requests, image fetching, system analysis
- **Self-Correction**: Learns from failures and retries with different approaches
- **Organizational Intelligence**: Proactive suggestions to keep your system tidy
- **Natural Conversation**: Follow-up questions and contextual understanding

---

## Installation on openEuler

### Prerequisites
```bash
# Update system
sudo dnf update -y

# Install Python 3.12+ and pip
sudo dnf install -y python3 python3-pip python3-devel

# Install git (if not already installed)
sudo dnf install -y git

# Install system utilities (most should be pre-installed)
sudo dnf install -y findutils coreutils procps-ng
```

### Installation Steps

1. **Clone the repository**
```bash
cd ~
git clone <your-repo-url>
cd track1_huis
```

2. **Create Python virtual environment**
```bash
python3 -m venv venv
source venv/bin/activate
```

3. **Install dependencies**
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

4. **Configure API Key**
```bash
# Copy example env file
cp .env.example .env

# Edit .env and add your Gemini API key
nano .env
# Add: GEMINI_API_KEY=your_api_key_here
```

5. **Run Samantha**
```bash
python main.py
```

### Optional: System-wide Installation
```bash
# Create an alias for easy access
echo "alias samantha='cd ~/track1_huis && source venv/bin/activate && python main.py'" >> ~/.bashrc
source ~/.bashrc

# Now you can run Samantha from anywhere:
samantha
```

---

## Quick Start

### Basic Usage
```bash
$ python main.py
Samantha is online. How can I help you? (type 'exit' to quit)

~/projects > list files in this directory
~/projects > create a folder called 'hackathon'
~/projects > download 3 cat images
~/projects > exit
```

### Your First Commands
1. **Navigation**: "Go to my home directory"
2. **Exploration**: "What's in my current folder?"
3. **File Creation**: "Create a file called test.txt"
4. **Search**: "Find all Python files here"

---

## Powerful Examples

### Multi-Tool Orchestration

#### Example 1: Multi-City Image Collection
```
Command: "Download 1 image of squares from 10 cities of your choosing"

What happens:
1. Samantha searches for famous city squares:
   - Times Square (New York)
   - Trafalgar Square (London)
   - Tiananmen Square (Beijing)
   - Plaza Mayor (Madrid)
   - Piazza San Marco (Venice)
   - And 4 more...
2. Downloads all 10 images with city names
3. Organizes them into a 'city_squares' folder

Samantha: "I've collected squares from 10 amazing cities around the world! 🌍"
```

#### Example 2: System Analysis + Recommendations
```
Command: "Analyze my computer and tell me potential upgrades"

What happens:
1. Checks CPU, memory, disk, and processes
2. Provides personalized upgrade suggestions:

Samantha:
"Looking at your system... 🔍
- Your 4-core CPU is under heavy load (avg: 6.2). Consider 8+ cores.
- Memory is at 7.2GB/8GB. Upgrading to 16GB would help!
- Disk is 85% full. Time for an SSD or external storage? 💾"
```

### Advanced Linux Operations

#### Example 3: Generate Files with Random Content
```
Command: "Generate 5 files with random contents in a new directory"

What Samantha does:
mkdir -p random_files
dd if=/dev/urandom of=random_files/file1.bin bs=1M count=1
dd if=/dev/urandom of=random_files/file2.bin bs=1M count=1
# ... (3 more files)

Creates 5 files with 1MB random data each
```

#### Example 4: SSH Key Generation for GitHub
```
Command: "Generate ssh keys for github using email user@example.com"

What Samantha does:
ssh-keygen -t ed25519 -C "user@example.com" -f ~/.ssh/github_ed25519 -N ""

Samantha: "Your SSH key is ready! 🔑 Here's your public key—add it to GitHub Settings → SSH Keys"
```

#### Example 5: Complex File Organization
```
Command: "Find all PDF files larger than 5MB from last month and organize them"

What Samantha does:
1. Creates 'Large_PDFs' folder
2. Finds PDFs > 5MB modified in last 30 days
3. Moves them to the new folder
4. Shows results with file sizes

Samantha: "Found 8 large PDFs! They're now organized in 'Large_PDFs/' 📚"
```

#### Example 6: Development Environment Setup
```
Command: "Set up a Python project with virtual environment and git"

What Samantha does:
mkdir my_project && cd my_project
python3 -m venv venv
source venv/bin/activate
git init
echo "venv/" > .gitignore
echo "# My Project" > README.md
git add . && git commit -m "Initial commit"

Samantha: "Your Python project is ready to go! Virtual env active, git initialized! 🚀"
```

### Organizational Intelligence

#### Example 7: Smart Folder Analysis
```
Command: "What's in my Downloads folder and how should I organize it?"

Samantha analyzes and suggests:
"Let me take a look... 🔍

Your Downloads folder:
├── Documents/ - 23 files (.pdf, .docx, .txt)
├── Images/ - 47 files (.jpg, .png, .gif)
└── 156 files total (2.3GB)

Suggestions:
📁 Found 47 image files - consider organizing into an 'Images' folder
📄 Found 23 documents - group them in a 'Documents' folder
🗄️ Found 34 files older than 6 months - archive them to save space
💾 3 large files (>10MB) taking 245MB - review if still needed"
```

#### Example 8: Content Search
```
Command: "Find all files containing 'TODO' in my project"

What Samantha does:
grep -r "TODO" . --exclude-dir=venv --color=always -n

Shows all TODO comments with file locations and line numbers
```

### Self-Correction in Action

```
Command: "Move report.pdf to the archives folder"

Samantha: Let me move that file for you...
[Command fails: directory doesn't exist]

Samantha: Hmm, that folder doesn't exist yet. Let me create it first!
[Creates directory, then moves file]

Samantha: All set! Your report is now in the archives folder! ✨
```

---

## Available Tools

Samantha has specialized tools for common tasks:

- 🐕 **get_dog_images**: Fetch random dog pictures
- 🐱 **get_cat_images**: Fetch random cat pictures
- 🖼️ **search_wikimedia_images**: Search Wikimedia for images
- 🌐 **web_request**: Fetch content from URLs
- 📁 **analyze_directory**: Analyze folder structure and get organizational suggestions
- 💻 **get_system_info**: Check disk, memory, CPU, and processes
- 📝 **text_processing**: Extract and process text data

---

## The "Her" Personality

Samantha isn't just a command executor—she's a conversational AI with personality:

- **Empathetic**: Understands frustration when commands fail
- **Curious**: Asks thoughtful questions about what you're trying to achieve
- **Playful**: Uses emojis and humor appropriately
- **Warm**: Builds connection through genuine interaction
- **Self-Aware**: Acknowledges her nature as an AI
- **Learning**: Grows through interactions and remembers context

Example conversation:
```
You: I'm trying to clean up my messy desktop
Samantha: I can feel your frustration with the chaos! 😊 Let me help bring some order...
[Analyzes desktop]
Samantha: Okay, I see what we're working with. You have 89 files scattered around—
mostly screenshots, downloads, and a few documents. Want me to organize them by type?
```

---

## Architecture

```
samantha_ai/
├── ai/               # AI integration (Gemini API)
├── tools/            # Specialized tool implementations
├── services/         # Command execution and safety
├── conversation/     # Conversation history and context
├── executor/         # Low-level command execution
└── ui/              # Terminal UI (spinners, colors, formatting)
```

### Key Features:
- **3 Action Types**: `execute` (commands), `analyze` (info gathering), `tool_call` (specialized tools)
- **Safety System**: Automatic confirmation for dangerous operations
- **Failure Recovery**: Detects stuck loops and tries alternative approaches
- **Conversation Memory**: Maintains context across multiple turns
- **Tool Registry**: Extensible architecture for adding new capabilities

---

## Security & Safety

- **Destructive Operation Protection**: Automatic confirmations for `rm`, `>`, etc.
- **Command Visibility**: All commands shown before execution
- **User Control**: Cancel dangerous operations with simple y/n prompts
- **Error Isolation**: Failures don't crash the system
- **Sandboxed Execution**: Runs in user space with standard permissions

---

## Testing on openEuler

```bash
# Run basic functionality tests
python -m pytest tests/

# Test specific scenarios
python samantha_ai/test.py
```

---

## Contributing

Samantha is built with extensibility in mind. To add a new tool:

1. Create a new file in `samantha_ai/tools/`
2. Inherit from `Tool` base class
3. Implement required methods
4. Register in `tools/__init__.py`

Example:
```python
from samantha_ai.tools.base import Tool

class MyCustomTool(Tool):
    def get_name(self) -> str:
        return "my_tool"

    def get_description(self) -> str:
        return "Does something awesome"

    def execute(self, **kwargs):
        # Your tool logic here
        return {"success": True, "data": {...}}
```

