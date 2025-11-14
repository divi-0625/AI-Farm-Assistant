import json

with open("rules.json", "r", encoding="utf-8") as f:
    RULES = json.load(f)

def get_rule_based_response(query):
    query_lower = query.lower().strip()
    return RULES.get(query_lower, "Sorry, I don't have an answer for that.")