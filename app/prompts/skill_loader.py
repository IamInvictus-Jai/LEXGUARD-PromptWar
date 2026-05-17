from pathlib import Path


def load_skill_prompt() -> str:
    skill_path = Path(__file__).parent.parent.parent.parent / "LexGuard-SKILL.md"

    if not skill_path.exists():
        raise FileNotFoundError(f"SKILL.md not found at {skill_path}")

    with open(skill_path, "r", encoding="utf-8") as f:
        content = f.read()

    if content.startswith("---"):
        parts = content.split("---", 2)
        if len(parts) >= 3:
            content = parts[2].strip()

    return content
