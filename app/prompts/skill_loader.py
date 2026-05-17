from pathlib import Path
import os


def load_skill_prompt() -> str:
    """
    Load the LexGuard SKILL.md system prompt.
    Tries multiple locations to ensure it works in different environments.
    """
    # Try multiple possible locations
    possible_paths = [
        # In the backend directory (fallback copy)
        Path(__file__).parent.parent.parent / "LexGuard-SKILL.md",
        # Relative to this file (development - parent directory)
        Path(__file__).parent.parent.parent.parent / "LexGuard-SKILL.md",
        # Relative to project root
        Path(__file__).parent.parent.parent / ".." / "LexGuard-SKILL.md",
        # Environment variable override
        Path(os.getenv("SKILL_FILE_PATH", "")) if os.getenv("SKILL_FILE_PATH") else None,
        # Current working directory
        Path.cwd() / "LexGuard-SKILL.md",
        Path.cwd().parent / "LexGuard-SKILL.md",
    ]
    
    # Filter out None values
    possible_paths = [p for p in possible_paths if p is not None]
    
    # Try each path
    for skill_path in possible_paths:
        if skill_path.exists():
            with open(skill_path, "r", encoding="utf-8") as f:
                content = f.read()
            
            # Strip frontmatter if present
            if content.startswith("---"):
                parts = content.split("---", 2)
                if len(parts) >= 3:
                    content = parts[2].strip()
            
            return content
    
    # If none found, raise error with all attempted paths
    attempted = "\n  - ".join(str(p) for p in possible_paths)
    raise FileNotFoundError(
        f"SKILL.md not found. Tried:\n  - {attempted}\n\n"
        f"Set SKILL_FILE_PATH environment variable to specify the location."
    )
