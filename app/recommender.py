import json
import os
from openai import OpenAI

# Load champion data
def load_champions():
    data_path = os.path.join(os.path.dirname(__file__), "../data/champions.json")
    with open(data_path, "r") as f:
        return json.load(f)

CHAMPIONS = load_champions()

def filter_champions(user_role=None, user_difficulty=None, user_playstyle=None):
    """Filter champions based on user preferences."""
    filtered = CHAMPIONS

    if user_role and user_role != "Any":
        filtered = [c for c in filtered if user_role.lower() in [r.lower() for r in c["role"]]]

    if user_difficulty and user_difficulty != "Any":
        filtered = [c for c in filtered if c["difficulty"].lower() == user_difficulty.lower()]

    if user_playstyle and user_playstyle != "Any":
        filtered = [c for c in filtered if user_playstyle.lower() in [p.lower() for p in c["playstyle"]]]

    # Fall back to all champions if too restrictive
    if len(filtered) == 0:
        filtered = CHAMPIONS

    return filtered[:5]  # Return top 5 candidates for the LLM to choose from

def build_context(champions):
    """Build a readable context string from champion data."""
    context_parts = []
    for champ in champions:
        context_parts.append(f"""
Champion: {champ['name']}
- Role(s): {', '.join(champ['role'])}
- Difficulty: {champ['difficulty']}
- Playstyle: {', '.join(champ['playstyle'])}
- Description: {champ['description']}
- Win Rate: {champ['win_rate']}% | Pick Rate: {champ['pick_rate']}%
- Core Build: {', '.join(champ['core_build'])}
- Starter Items: {', '.join(champ['starter_items'])}
- Runes: {champ['runes']}
- Tips: {champ['tips']}
""")
    return "\n---\n".join(context_parts)

def get_recommendation(user_query, api_key, role=None, difficulty=None, playstyle=None):
    """
    Main GenAI recommendation function.
    Returns structured recommendations using OpenAI.
    """
    client = OpenAI(api_key=api_key)

    # Retrieve relevant champions
    candidates = filter_champions(role, difficulty, playstyle)
    context = build_context(candidates)

    system_prompt = """You are a friendly League of Legends coach helping beginner players.
You will be given data about several champions and a player's request.
Your job is to recommend the TOP 3 most suitable champions from the provided data.

For each recommendation, provide:
1. Champion name
2. Why it matches the player's request (2-3 sentences, beginner-friendly language)
3. The recommended core build (from the data)
4. One simple tip to get started

Keep your language simple, encouraging, and easy to understand for someone new to the game.
Do NOT recommend champions outside the provided data.
Format your response clearly with numbered sections for each champion."""

    user_message = f"""Player's request: "{user_query}"

Available champion data:
{context}

Please recommend the top 3 champions from this data that best match the player's request."""

    response = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message}
        ],
        temperature=0.7,
        max_tokens=800
    )

    return response.choices[0].message.content

def get_baseline_recommendation(role=None, difficulty=None, playstyle=None):
    """
    Baseline system: simple filtered stats display, no LLM.
    Mimics what OPGG-style tools show (raw data only).
    """
    candidates = filter_champions(role, difficulty, playstyle)

    lines = ["**Baseline Results (Raw Statistics — no explanation)**\n"]
    for i, champ in enumerate(candidates[:3], 1):
        lines.append(f"**{i}. {champ['name']}**")
        lines.append(f"- Role: {', '.join(champ['role'])}")
        lines.append(f"- Win Rate: {champ['win_rate']}%")
        lines.append(f"- Pick Rate: {champ['pick_rate']}%")
        lines.append(f"- Core Build: {', '.join(champ['core_build'])}")
        lines.append("")

    return "\n".join(lines)
