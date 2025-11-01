import os

def _last_token(text: str) -> str:
    toks = text.strip().split()
    return toks[-1] if toks else ""

def parse_natural_command(query: str) -> str:
    q = (query or "").lower().strip()

    # Create folder
    if "create" in q and "folder" in q:
        if "called" in q:
            name = q.split("called", 1)[1].strip().replace(" ", "_")
        elif "named" in q:
            name = q.split("named", 1)[1].strip().replace(" ", "_")
        else:
            name = "new_folder"
        return f"mkdir {name}"

    # Delete / remove
    if "delete" in q or "remove" in q:
        target = _last_token(q)
        return f"rm {target}"

    # Change directory
    if "change directory" in q or "go to" in q or "open folder" in q or "cd to" in q:
        # naive: take last token as folder name
        target = _last_token(q)
        return f"cd {target}"

    # List / where
    if "list files" in q or "show files" in q or "what's here" in q or "whats here" in q:
        return "ls"

    if "where am i" in q or "current directory" in q:
        return "pwd"

    # Stats
    if "cpu" in q:
        return "cpu"
    if "memory" in q or "ram" in q:
        return "mem"
    if "processes" in q or "tasks" in q:
        return "ps"

    # Fallback to original (let executor handle)
    return query
