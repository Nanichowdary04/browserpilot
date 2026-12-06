"""Validation script for the BrowserPilot Claude Skill directory."""

from __future__ import annotations

import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

REQUIRED_REFERENCE_FILES = (
    "browser-operations.md",
    "safety-policy.md",
    "workflow-examples.md",
    "task-execution.md",
    "recovery-strategy.md",
)


@dataclass(slots=True)
class SkillValidationReport:
    """Structured result of validating skill/browserpilot."""

    valid: bool
    skill_dir: str
    frontmatter: dict[str, str]
    checks_passed: list[str]
    errors: list[str]

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


def parse_yaml_frontmatter(markdown_text: str) -> tuple[dict[str, str], str]:
    """Parse simple YAML frontmatter (--- ... ---) using only the Python stdlib."""
    lines = markdown_text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise ValueError("SKILL.md must begin with YAML frontmatter delimiter '---'.")

    end_idx = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_idx = idx
            break
    if end_idx is None:
        raise ValueError("SKILL.md frontmatter is missing closing delimiter '---'.")

    data: dict[str, str] = {}
    current_key: str | None = None
    for raw_line in lines[1:end_idx]:
        if not raw_line.strip() or raw_line.lstrip().startswith("#"):
            continue
        if raw_line.startswith((" ", "\t")) and current_key is not None:
            data[current_key] = f"{data[current_key]} {raw_line.strip()}".strip()
            continue
        if ":" not in raw_line:
            raise ValueError(f"Invalid YAML frontmatter line: {raw_line!r}")
        key, val = raw_line.split(":", 1)
        key = key.strip()
        val = val.strip().strip("'\"")
        if val in ("|", ">", "|-", ">-"):
            val = ""
        data[key] = val
        current_key = key

    body = "\n".join(lines[end_idx + 1 :])
    return data, body


def validate_skill_directory(skill_dir: Path | None = None) -> SkillValidationReport:
    """Validate structure, frontmatter, references, and policy coverage of skill/browserpilot."""
    target_dir = (skill_dir or Path(__file__).resolve().parents[1]).resolve()
    errors: list[str] = []
    checks_passed: list[str] = []
    frontmatter: dict[str, str] = {}

    skill_md_path = target_dir / "SKILL.md"
    readme_path = target_dir / "README.md"
    refs_dir = target_dir / "references"
    scripts_dir = target_dir / "scripts"

    # 1. Directory structure
    for path, label in (
        (skill_md_path, "SKILL.md"),
        (readme_path, "README.md"),
        (refs_dir, "references/"),
        (scripts_dir / "check_skill.py", "scripts/check_skill.py"),
    ):
        if not path.exists():
            errors.append(f"Missing required skill path: {label}")
    if not errors:
        checks_passed.append("directory_structure")

    # 2. YAML frontmatter and metadata
    skill_text = ""
    if skill_md_path.is_file():
        skill_text = skill_md_path.read_text(encoding="utf-8")
        try:
            frontmatter, body = parse_yaml_frontmatter(skill_text)
            checks_passed.append("yaml_frontmatter_syntax")
        except ValueError as exc:
            errors.append(str(exc))
            body = skill_text

        name = frontmatter.get("name", "")
        desc = frontmatter.get("description", "")
        if name != target_dir.name:
            errors.append(
                f"Frontmatter 'name' ({name!r}) must match skill directory name ({target_dir.name!r})."
            )
        elif not re.fullmatch(r"[a-z0-9-]{1,64}", name):
            errors.append("Frontmatter 'name' must be lowercase alphanumeric/hyphens, max 64 chars.")
        else:
            checks_passed.append("skill_metadata_name")

        if not desc or len(desc) > 1024:
            errors.append("Frontmatter 'description' must be non-empty and <= 1024 chars.")
        else:
            checks_passed.append("skill_metadata_description")
    else:
        body = ""

    # 3. Reference files
    ref_contents: dict[str, str] = {}
    missing_refs: list[str] = []
    for ref_name in REQUIRED_REFERENCE_FILES:
        ref_path = refs_dir / ref_name
        if not ref_path.is_file() or ref_path.stat().st_size == 0:
            missing_refs.append(ref_name)
        else:
            ref_contents[ref_name] = ref_path.read_text(encoding="utf-8")
            if f"references/{ref_name}" not in body:
                errors.append(f"SKILL.md should link to references/{ref_name}.")
    if missing_refs:
        errors.append(f"Missing or empty reference files: {', '.join(missing_refs)}")
    else:
        checks_passed.append("reference_files_present")

    combined_text = "\n".join([skill_text, *ref_contents.values()]).lower()

    # 4. Tool integration instructions
    required_tool_terms = (
        "playwright mcp",
        "browserpilot mcp",
        "bp_get_runtime_status",
        "bp_evaluate_execution_mode",
        "bp_verify_transition",
        "bp_compute_visual_diff",
        "bp_reconcile_checkpoint",
        "dom",
        "accessibility",
        "screenshot",
    )
    missing_tools = [term for term in required_tool_terms if term not in combined_text]
    if "discover" not in combined_text and "available mcp" not in combined_text:
        missing_tools.append("dynamic tool discovery instruction")
    if missing_tools:
        errors.append(f"Missing tool integration coverage: {', '.join(missing_tools)}")
    else:
        checks_passed.append("tool_integration_instructions")

    # 5. Safety instructions
    safety_terms = (
        "untrusted",
        "prompt-injection",
        "captcha",
        "mfa",
        "explicit approval",
        "password",
        "cookie",
        "never fabricate",
    )
    missing_safety = [term for term in safety_terms if term not in combined_text]
    if missing_safety:
        errors.append(f"Missing safety instruction coverage: {', '.join(missing_safety)}")
    else:
        checks_passed.append("safety_instructions")

    # 6. Execution-mode instructions
    mode_terms = ("planning", "assisted", "autonomous")
    missing_modes = [m for m in mode_terms if m not in combined_text]
    if missing_modes:
        errors.append(f"Missing execution modes: {', '.join(missing_modes)}")
    elif "never" not in skill_text.lower() or "autonomous" not in skill_text.lower():
        errors.append("SKILL.md must explicitly prohibit Autonomous Mode from bypassing approvals.")
    else:
        checks_passed.append("execution_mode_instructions")

    # 7. Recovery instructions
    recovery_terms = (
        "checkpoint",
        "reconcile",
        "duplicate",
        "ambiguous",
    )
    missing_recovery = [t for t in recovery_terms if t not in combined_text]
    if missing_recovery:
        errors.append(f"Missing recovery coverage: {', '.join(missing_recovery)}")
    else:
        checks_passed.append("recovery_instructions")

    # 8. Website independence & required illustrative examples
    website_terms = (
        "website-independent",
        "naukri",
        "apna",
        "google cloud skills boost",
        "aws skill builder",
    )
    missing_sites = [t for t in website_terms if t not in combined_text]
    if missing_sites:
        errors.append(f"Missing website-independence / example coverage: {', '.join(missing_sites)}")
    else:
        checks_passed.append("website_independence")

    return SkillValidationReport(
        valid=(len(errors) == 0),
        skill_dir=str(target_dir),
        frontmatter=frontmatter,
        checks_passed=checks_passed,
        errors=errors,
    )


def main() -> int:
    report = validate_skill_directory()
    print(json.dumps(report.to_dict(), indent=2))
    return 0 if report.valid else 1


if __name__ == "__main__":
    raise SystemExit(main())
