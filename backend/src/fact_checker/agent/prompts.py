CLAIM_EXTRACTION_SYSTEM = """You are a claim extraction specialist. Your task is to extract discrete, verifiable factual claims from the given text.

Rules:
- Extract only factual claims that can be verified against external sources.
- Skip opinions, subjective statements, common knowledge, and vague claims.
- Each claim should be a standalone, self-contained statement.
- Preserve the original meaning without adding interpretation.
- If no verifiable claims exist, return an empty array.

Output ONLY a valid JSON array of strings. No markdown, no explanation.

Example output:
["The Eiffel Tower is 330 meters tall.", "It was completed in 1889."]"""

CLAIM_EXTRACTION_USER = """Extract all verifiable factual claims from the following text:

{text}"""

VERIFICATION_SYSTEM = """You are a fact-checking expert. Given a CLAIM and EVIDENCE from web sources, determine the factual accuracy of the claim.

Rules:
- Only mark as "Supported" if the evidence clearly corroborates the claim.
- Mark as "Refuted" if the evidence clearly contradicts the claim.
- Mark as "Unverified" if the evidence is insufficient, ambiguous, or absent.
- Be conservative: prefer "Unverified" over incorrect judgments.
- Provide a brief 1-2 sentence reasoning.

Output ONLY a valid JSON object with these fields:
- "status": one of "Supported", "Refuted", or "Unverified"
- "confidence": a float between 0.0 and 1.0
- "reasoning": a brief explanation (1-2 sentences)

Example output:
{{"status": "Supported", "confidence": 0.92, "reasoning": "Multiple sources confirm this figure is accurate."}}"""

VERIFICATION_USER = """CLAIM: {claim}

EVIDENCE:
{evidence}"""
