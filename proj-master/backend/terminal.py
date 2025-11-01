import os
import shutil
import psutil
from typing import Dict, List
from ai_parser import parse_natural_command

SAFE_COMMANDS = {"ls", "pwd", "cd", "mkdir", "rm", "cpu", "mem", "ps", "help", "history", "exit"}

class Terminal:
    def __init__(self):
        self.history: List[str] = []

    def get_help(self) -> str:
        return (
            "Available commands:\n"
            "  ls                - List files in current directory\n"
            "  pwd               - Show current directory\n"
            "  cd <dir>          - Change directory\n"
            "  mkdir <name>      - Create a new folder\n"
            "  rm <file/folder>  - Remove file or folder\n"
            "  cpu               - Show CPU usage %\n"
            "  mem               - Show memory usage\n"
            "  ps                - List running processes\n"
            "  history           - Show command history\n"
            "  help              - Show this help message\n"
            "  exit              - (no-op here) close client UI\n"
            "\nNatural Language examples:\n"
            '  "create a folder called test"\n'
            '  "show me cpu usage"\n'
            '  "delete file notes.txt"\n'
            '  "go to downloads"\n'
        )

    def get_stats(self) -> Dict:
        mem = psutil.virtual_memory()
        processes = [{"pid": p.info["pid"], "name": p.info["name"]} for p in psutil.process_iter(["pid", "name"])]
        return {
            "cpu_percent": psutil.cpu_percent(interval=0.2),
            "memory": {
                "percent": mem.percent,
                "used_mb": mem.used // (1024 * 1024),
                "total_mb": mem.total // (1024 * 1024),
            },
            "processes": processes[:100],  # cap to keep payload small
            "cwd": os.getcwd(),
        }

    def _run_builtin(self, cmd: str, args: List[str]) -> str:
        if cmd == "ls":
            items = sorted(os.listdir())
            return "\n".join(items)
        if cmd == "pwd":
            return os.getcwd()
        if cmd == "cd":
            if not args:
                return "Usage: cd <directory>"
            try:
                os.chdir(args[0])
                return ""
            except FileNotFoundError:
                return f"No such directory: {args[0]}"
            except NotADirectoryError:
                return f"Not a directory: {args[0]}"
        if cmd == "mkdir":
            if not args:
                return "Usage: mkdir <folder_name>"
            os.mkdir(args[0])
            return f"Folder created: {args[0]}"
        if cmd == "rm":
            if not args:
                return "Usage: rm <file_or_folder>"
            target = args[0]
            if os.path.isdir(target):
                shutil.rmtree(target)
                return f"Folder removed: {target}"
            if os.path.isfile(target):
                os.remove(target)
                return f"File removed: {target}"
            return f"No such file or folder: {target}"
        if cmd == "cpu":
            return f"CPU Usage: {psutil.cpu_percent(interval=0.5)} %"
        if cmd == "mem":
            mem = psutil.virtual_memory()
            used = mem.used // (1024 * 1024)
            total = mem.total // (1024 * 1024)
            return f"Memory Usage: {mem.percent}% ({used}MB / {total}MB)"
        if cmd == "ps":
            lines = []
            for proc in psutil.process_iter(["pid", "name"]):
                lines.append(f"PID {proc.info['pid']} - {proc.info['name']}")
            return "\n".join(lines[:200])
        if cmd == "history":
            return "\n".join(f"{i+1}: {h}" for i, h in enumerate(self.history))
        if cmd == "help":
            return self.get_help()
        if cmd == "exit":
            # Frontend handles closing; here we just acknowledge.
            return "Use the UI to close the session."
        return f"Command not found: {cmd}"

    def execute(self, raw_input: str) -> Dict:
        raw_input = (raw_input or "").strip()
        if not raw_input:
            return {"command": "", "interpreted": "", "output": "", "cwd": os.getcwd()}

        self.history.append(raw_input)

        # If the first token is not a known builtin, try NL parsing
        parts = raw_input.split()
        cmd = parts[0]
        args = parts[1:]

        interpreted = raw_input
        if cmd not in SAFE_COMMANDS:
            interpreted = parse_natural_command(raw_input)
            parts = interpreted.split()
            cmd = parts[0] if parts else ""
            args = parts[1:]

        try:
            if cmd in SAFE_COMMANDS:
                out = self._run_builtin(cmd, args)
            else:
                out = f"Command not found: {cmd}"
        except Exception as e:
            out = f"Error: {e}"

        return {
            "command": raw_input,
            "interpreted": interpreted,
            "output": out,
            "cwd": os.getcwd(),
        }
