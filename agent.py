import anthropic
import requests
import sys
from bs4 import BeautifulSoup

# --- Configuration ---
API_KEY = "your-api-key-here"
MAX_PAGES = 3

client = anthropic.Anthropic(api_key=API_KEY)

# --- Tool definition ---
tools = [
    {
        "name": "fetch_page",
        "description": "Fetches the text content of a web page. Use this to read a company's website. You can call it multiple times for different URLs.",
        "input_schema": {
            "type": "object",
            "properties": {
                "url": {
                    "type": "string",
                    "description": "The full URL to fetch, e.g. https://example.com"
                }
            },
            "required": ["url"]
        }
    }
]

# --- Tool execution ---
def fetch_page(url):
    try:
        response = requests.get(url, timeout=10)
        soup = BeautifulSoup(response.text, "html.parser")
        text = soup.get_text(separator=" ", strip=True)
        return text[:3000]
    except Exception as e:
        return f"Error fetching page: {str(e)}"

# --- Agent loop ---
def run_agent(company_url):
    print(f"\nStarting agent for: {company_url}\n")

    messages = [
        {
            "role": "user",
            "content": f"Research this company and give me a structured PM briefing: {company_url}. Focus on: what the product does, who it is for, how it makes money, and any signals about product direction."
        }
    ]

    pages_fetched = 0

    while True:
        response = client.messages.create(
            model="claude-opus-4-6",
            max_tokens=2000,
            tools=tools,
            messages=messages
        )

        print(f"Claude stop reason: {response.stop_reason}")

        # Claude wants to use a tool
        if response.stop_reason == "tool_use":
            messages.append({"role": "assistant", "content": response.content})
            tool_results = []
            guardrail_hit = False

            for block in response.content:
                if block.type == "tool_use":
                    url = block.input["url"]

                    if pages_fetched >= MAX_PAGES:
                        print(f"Guardrail hit: already fetched {MAX_PAGES} pages.")
                        result = "Page limit reached."
                        guardrail_hit = True
                    else:
                        print(f"Claude is fetching: {url}")
                        result = fetch_page(url)
                        pages_fetched += 1

                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": result
                    })

            messages.append({"role": "user", "content": tool_results})

            if guardrail_hit:
                messages.append({
                    "role": "user",
                    "content": "You have reached the page limit. Do not fetch any more pages. Write the PM briefing now using only what you have already read."
                })

        # Stopping condition: Claude has finished
        elif response.stop_reason == "end_turn":
            messages.append({"role": "assistant", "content": response.content})
            final_text = next((b.text for b in response.content if hasattr(b, "text")), "No briefing generated.")
            print("\n--- PM BRIEFING ---\n")
            print(final_text)
            break

        else:
            print(f"Unexpected stop reason: {response.stop_reason}. Stopping.")
            break

# --- Run it ---
url = sys.argv[1] if len(sys.argv) > 1 else "https://www.pubx.ai"
run_agent(url)