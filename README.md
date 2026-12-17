# LLM Assistant for Odoo 19

An Odoo 19 Community module that adds an AI chat assistant inside the Odoo web client. Built during my AI/Dev internship at Avionav (July 2026).

A chat icon in Odoo's top bar opens a chat window. Each user's conversations are saved in Odoo, and the assistant answers with the model chosen in **Settings**: a local Llama model through Ollama (free, nothing leaves the server), Claude, or GPT.

## How it works

```mermaid
flowchart LR
    U[User in Odoo] -->|types a message| W[Chat window<br/>OWL component, top bar]
    W -->|JSON-RPC /llm_assistant/chat| C[Controller]
    C -->|saves messages| DB[(llm.conversation<br/>llm.message)]
    C -->|last 20 messages| S[llm.service]
    S --> O[Ollama, local<br/>llama3.2:1b]
    S --> A[Anthropic API]
    S --> G[OpenAI API]
```

| Part | File | What it does |
|---|---|---|
| Chat window | `static/src/chat/`, `static/src/systray/` | OWL component in the top bar; Enter to send, loading state, error messages |
| Controller | `controllers/main.py` | `/llm_assistant/chat` route; creates the conversation, stores messages, checks the conversation belongs to the current user |
| Models | `models/llm_conversation.py` | `llm.conversation` (one per user chat) and `llm.message` (role + content), deleted together |
| LLM service | `models/llm_service.py` | One `generate()` call for three providers; clear errors for timeouts, bad keys and unreachable servers |
| Settings | `models/res_config_settings.py`, `views/` | Provider, model name, API key (hidden field) and endpoint, stored as Odoo system parameters |
| Tests | `tests/test_conversation.py` | 4 tests: message order, ownership, cascade delete, and the Anthropic call with a mocked API (no real request) |

## Why a local model by default

Ollama runs the model on the company's own machine, so there is no per-request cost and no business data is sent to an outside API. The cloud providers stay available as an option when better answers matter more than cost.

## Run it

Requires Odoo 19 Community (developed on Ubuntu 24.04 in WSL2) and, for the local option, [Ollama](https://ollama.com):

```bash
ollama pull llama3.2:1b
# put this folder in your addons path, then:
./odoo-bin -c odoo.conf -d mydb -i llm_assistant
```

In Odoo, open **Settings → LLM Assistant**, choose **Ollama (local)** and model `llama3.2:1b`, then click the chat icon in the top bar.

Run the tests:

```bash
./odoo-bin -c odoo.conf -d test_db -i llm_assistant --test-enable --stop-after-init
```

## Limitations

- Replies arrive all at once (no streaming), so a small local model on CPU can take several seconds.
- The assistant does not read Odoo records yet: it answers general questions, not "what are my open invoices?".
- Conversations are not listed in the interface; a new chat window starts a new conversation.
