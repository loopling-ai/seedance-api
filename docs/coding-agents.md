# Have a coding agent write it

Paste this into Claude Code, Codex, Cursor or another agent, in your project:

```text
Add Seedance video generation to this codebase with the loopling REST API.

Read first: https://loopling.ai/developers/docs/create-video-generation.md
and https://loopling.ai/developers/docs/get-video-generation.md

- Base URL https://loopling.ai/v1. Header "Authorization: Bearer $LOOPLING_API_KEY".
  Read the key from the environment, on the server only.
- Submit: POST /video/generations with model, prompt, resolution, aspect_ratio, duration
  (an integer). It answers 202 with an id. Store the id at once.
- Wait: GET /video/generations/{id} every 5 seconds until status is succeeded, failed or
  cancelled. No timeout of your own.
- Download: GET /video/generations/{id}/content, following the redirect.
- Send an Idempotency-Key with every submit, and the same one with every retry of it: after
  no answer, 429, 500, 502 or 503, once Retry-After has passed, unless retryable is false.
  Take a new key only when the answer is a 202 that already reads "failed". Fix any other
  error, never resend it.
- Use seedance-2.6-flash at 480p while building. Take limits and prices from
  GET /models (no key needed), never from memory.
- Do not invent endpoints or fields. If the answer has ignored_parameters, a field is wrong.
- Tests mock the HTTP calls. Ask before running anything that renders: it spends credit.
```

[Quickstart](https://loopling.ai/developers/quickstart) has a longer brief to copy, which covers a move from fal too.

## Rules for the project

To keep it right in later sessions, add this to `CLAUDE.md` or `AGENTS.md`:

```markdown
## Video (loopling API)
- Key: LOOPLING_API_KEY, server only. Docs: https://loopling.ai/llms.txt
- Submit, store the id, poll every 5 seconds. Never submit again to find out what happened.
- Prices and limits come from https://loopling.ai/v1/models. Do not hardcode them.
- A render spends credit. Ask before you run one.
```

## Docs an agent can read

| | |
| --- | --- |
| The index | <https://loopling.ai/llms.txt> |
| Every docs page in one file | <https://loopling.ai/llms-full.txt> |
| One docs page | Its address with `.md` after it |
| Models, limits and prices as JSON | <https://loopling.ai/v1/models> |

```bash
curl -s https://loopling.ai/developers/docs/webhooks.md
curl -s https://loopling.ai/v1/models | jq '.data[] | select(.id == "seedance-2.6-flash") | {constraints, pricing}'
```

## Give the agent a key that cannot run away

Create a key for it alone on [API keys](https://loopling.ai/developers/keys), with a spending limit. When the limit is reached that key stops, and yours go on.

## An agent that makes videos

In Claude Code, Codex, Cursor and Gemini CLI that tool is ready: our [video generation MCP server](https://github.com/loopling-ai/video-generation-mcp), with no API key.

In an agent you build yourself, give it one function: a prompt in, an id out, and a second to read the id. A schema that matches the API:

```json
{
  "name": "make_clip",
  "description": "Start a Seedance video clip. Returns an id at once. Read it with read_clip until the status is succeeded.",
  "input_schema": {
    "type": "object",
    "properties": {
      "prompt": { "type": "string", "description": "One action, the light, the camera, the sounds" },
      "duration": { "type": "integer", "minimum": 4, "maximum": 30 },
      "aspect_ratio": { "type": "string", "enum": ["16:9", "9:16", "1:1"] }
    },
    "required": ["prompt", "duration"]
  }
}
```

Set the model and the resolution in your code, not in the schema, so the agent cannot raise the price.
