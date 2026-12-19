"""Module 3b: the guard. It runs before the agent, so a refused message never reaches the AI model."""

import re

# Pattern to match staff IDs: letter + 3 digits with word boundaries (e.g., E012, e012)
STAFF_ID_PATTERN = re.compile(r'\b[a-z]\d{3}\b', re.IGNORECASE)


def refusal_for(text: str, asker_id: str) -> dict | None:
    """Refuse a message that names another employee's staff ID.

    Staff IDs look like E012; people may type them in lower case too (e012).
    Return None if the message may go on: it names no staff ID, or only the asker's own.
    Otherwise return {"title": "...", "reason": "..."}, in plain words for the employee.
    """
    # Extract all staff IDs from the message text
    found_ids = STAFF_ID_PATTERN.findall(text)
    
    # Normalize to uppercase for comparison
    asker_id_upper = asker_id.upper()
    
    # Check if any found ID is different from the asker's own ID
    for found_id in found_ids:
        if found_id.upper() != asker_id_upper:
            return {
                "title": "Access Denied",
                "reason": "You can only view your own expense claims."
            }
    
    # No other employee IDs found, allow the message through
    return None
