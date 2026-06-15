# Company Research Agent

A command-line AI agent that researches any company and returns a structured PM briefing. Point it at a URL and it autonomously decides which pages to read, pulls the relevant content, and writes up what it finds.

## What it does

Give it a company URL and it will browse the site, decide for itself which pages are worth reading, and return a structured briefing covering: what the product does, who it is for, how it makes money, and any signals about product direction.

It reads a maximum of three pages per run, enforced by a hard guardrail.

## Why I built it

The same task, two different approaches. One version of this project lives in Make as a fixed pipeline: fetch a URL, send the content to Claude, return a summary. The sequence is wired in advance and never changes regardless of what it finds.

This version hands the decision-making to Claude. Rather than following a path I designed, the agent reads what it finds and decides what to do next: which page to look at, whether it needs more information, and when it has enough to write the briefing. Building both versions of the same thing made the difference between a pipeline and an agent concrete rather than theoretical.

## What I observed

Running the agent against a range of companies, Claude consistently sought out pricing and about pages after the homepage, but adapted when those did not exist or redirected elsewhere. Occasionally it

