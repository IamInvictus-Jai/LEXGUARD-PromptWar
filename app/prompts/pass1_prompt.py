def build_pass1_prompt(contract_text: str, definitions_ledger: dict[str, str] | None = None) -> str:
    prompt_parts = [
        "# PASS 1: CLAUSE EXTRACTION",
        "",
        "Your task is to extract ALL clauses from the contract below, identify their dependencies, and build a definitions ledger.",
        "",
        "Follow the Pass 1 Output schema exactly as specified in Section 5.1 of your system prompt.",
        "",
    ]

    if definitions_ledger:
        prompt_parts.extend([
            "## Definitions Ledger (from previous chunk):",
            "",
            "```json",
            str(definitions_ledger),
            "```",
            "",
            "Carry forward these definitions and add any new ones found in this chunk.",
            "",
        ])

    prompt_parts.extend([
        "## Contract Text:",
        "",
        contract_text,
        "",
        "---",
        "",
        "CRITICAL INSTRUCTIONS:",
        "1. Output valid JSON only. No markdown fences. No explanatory text.",
        "2. Every clause MUST have a 'category' field (use 'other' if unsure).",
        "3. Every clause MUST have an 'initial_risk_signal' field (use 'none' if unsure).",
        "4. All list fields (defined_terms_used, references_clause_ids, modifies_clause_ids) must be arrays, not null.",
        "5. The 'definitions_ledger' must be an object, not null.",
        "6. The 'missing_standard_clauses' must be an array, not null.",
    ])

    return "\n".join(prompt_parts)
