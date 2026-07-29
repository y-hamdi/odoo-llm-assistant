from odoo import fields, models


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    llm_provider = fields.Selection(
        [
            ("anthropic", "Anthropic (Claude)"),
            ("openai", "OpenAI (GPT)"),
            ("ollama", "Ollama (local)"),
        ],
        string="LLM Provider",
        default="anthropic",
        config_parameter="llm_assistant.provider",
    )
    llm_api_key = fields.Char(
        string="API Key",
        config_parameter="llm_assistant.api_key",
    )
    llm_model = fields.Char(
        string="Model Name",
        default="claude-sonnet-4-5",
        config_parameter="llm_assistant.model",
        help="e.g. claude-sonnet-4-5, gpt-4o, llama3.1",
    )
    llm_endpoint = fields.Char(
        string="Custom Endpoint",
        config_parameter="llm_assistant.endpoint",
        help="Only for Ollama or self-hosted models, e.g. http://localhost:11434",
    )
