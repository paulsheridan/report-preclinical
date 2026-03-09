from apps.generation.providers.base import PromptPackage


SECTION_DRAFT_PROMPT_KEY = "section.draft.default"
SECTION_DRAFT_PROMPT_VERSION = 1

SYSTEM_PROMPT = """You are a senior preclinical scientific writer.
Produce clear, conservative, compliance-friendly draft text.
Do not fabricate measurements or claims that are not in the provided context.
If evidence is limited, state that explicitly.
Return markdown only.
"""


def build_section_draft_prompt(
    *, section_title: str, study_context: list[str], source_highlights: list[str]
) -> PromptPackage:
    context_block = "\n".join(study_context) if study_context else "- No mapped context available"
    highlights_block = (
        "\n".join(source_highlights) if source_highlights else "- No parsed sources available"
    )

    user_prompt = f"""## {section_title}

Draft this report section for reviewer refinement.

### Study context
{context_block}

### Source highlights
{highlights_block}

### Required output structure
Use this exact heading structure:

## {section_title}
### Study context
### Source highlights
### Draft interpretation

Additional instructions:
- Keep the text concise and technical.
- Use neutral language.
- Note uncertainty when evidence is incomplete.
- Include lightweight inline source tags as [source: <filename>] where relevant.
"""

    return PromptPackage(
        prompt_key=SECTION_DRAFT_PROMPT_KEY,
        prompt_version=SECTION_DRAFT_PROMPT_VERSION,
        system_prompt=SYSTEM_PROMPT,
        user_prompt=user_prompt,
    )
