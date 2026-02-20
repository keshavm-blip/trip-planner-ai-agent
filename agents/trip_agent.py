import json
from typing import Dict, Any, List

from services.llm_service import LLMService
from tools.osm_tools import search_pois


class TripAgent:
    """
    Agent that orchestrates tool calls and builds itinerary.
    """

    def __init__(self):
        self.llm = LLMService()
        self.state: Dict[str, Any] = {
            "city": None,
            "interest": None,
            "pois": [],
            "itinerary": None
        }

    # -----------------------------
    # SYSTEM PROMPT (Strict Mode)
    # -----------------------------
    def system_prompt(self) -> str:
        return """
You are an AI travel planning agent.

You have access to the following tool:

1. search_pois(city: string, interest: string)

When you need to call a tool, respond ONLY in this JSON format:

{
  "action": "search_pois",
  "arguments": {
    "city": "CityName",
    "interest": "InterestCategory"
  }
}

If you have enough information to generate a final itinerary,
respond ONLY in this JSON format:

{
  "action": "final_answer",
  "itinerary": "Full itinerary text here"
}

DO NOT include extra text.
Return strict JSON only.
"""

def run(self, user_input: str) -> str:
    """
    Main agent loop.
    """

    messages = [
        {"role": "system", "content": self.system_prompt()},
        {"role": "user", "content": user_input}
    ]

    for _ in range(5):  # max 5 reasoning steps

        response = self.llm.generate_response(messages)

        try:
            parsed = json.loads(response)
        except json.JSONDecodeError:
            return "Model did not return valid JSON."

        action = parsed.get("action")

        # -----------------------------
        # TOOL CALL
        # -----------------------------
        if action == "search_pois":
            args = parsed.get("arguments", {})

            city = args.get("city")
            interest = args.get("interest")

            if not city or not interest:
                return "Invalid tool arguments."

            self.state["city"] = city
            self.state["interest"] = interest

            pois = search_pois(city, interest)

            self.state["pois"] = pois

            # Feed tool result back to model
            tool_message = {
                "role": "user",
                "content": f"Tool result: {json.dumps(pois[:10])}"
            }

            messages.append({"role": "assistant", "content": response})
            messages.append(tool_message)

            continue

        # -----------------------------
        # FINAL ANSWER
        # -----------------------------
        elif action == "final_answer":
            itinerary = parsed.get("itinerary")
            self.state["itinerary"] = itinerary
            return itinerary

        else:
            return "Unknown action."

    return "Agent stopped after max iterations."
