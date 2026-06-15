# Company Research Agent

A command-line AI agent that researches any company and returns a structured PM briefing. Point it at a URL and it autonomously decides which pages to read, pulls the relevant content, and writes up what it finds.

## What it does

Give it a company URL and it will browse the site, decide for itself which pages are worth reading, and return a structured briefing covering: what the product does, who it is for, how it makes money, and any signals about product direction.

It reads a maximum of three pages per run, enforced by a hard guardrail.

## Why I built it

The same task, two different approaches. One version of this project lives in Make as a fixed pipeline: fetch a URL, send the content to Claude, return a summary. The sequence is wired in advance and never changes regardless of what it finds.

This version hands the decision-making to Claude. Rather than following a path I designed, the agent reads what it finds and decides what to do next: which page to look at, whether it needs more information, and when it has enough to write the briefing. Building both versions of the same thing made the difference between a pipeline and an agent concrete rather than theoretical.

## What I observed

Running the agent against a range of companies, Claude consistently sought out pricing and about pages after the homepage, but adapted when those did not exist or redirected elsewhere. Occasionally it surfaced things worth noting that I had not explicitly asked for, flagging the absence of certain messaging as a signal in itself. Output varied slightly between runs on the same URL, because Claude's decisions are not deterministic. A pipeline always produces the same output for the same input. An agent can vary.

## How to run it

Add your Anthropic API key to the API_KEY variable at the top of agent.py, then run:

python3 agent.py https://www.example.com

## How it works

The agent runs a loop:

1. Claude receives the goal and the company URL
2. Claude decides whether to fetch a page or write the briefing
3. If it fetches a page, the content is added to the conversation history and the loop runs again with full context
4. When Claude judges it has enough, it writes the briefing and stops

Two guardrails keep it constrained:

- Page cap: a maximum of three pages per run. If Claude tries to fetch a fourth, it receives a stop message rather than page content, and is told to write up what it already has
- Read-only tools: the agent can only fetch pages. It has no tools that write, post, or take any action with side effects

## Stack

- Python 3.9
- Anthropic Claude API (claude-opus-4-6)
- requests for page fetching
- beautifulsoup4 for stripping HTML down to readable text

## Limitations

- Fetches up to 3,000 characters per page, which is enough for most marketing sites but not for documentation or long-form content
- No memory between runs
- Some sites block automated requests or redirect to login walls