import logging

import requests

from odoo import models
from odoo.exceptions import UserError

_logger = logging.getLogger(__name__)

TIMEOUT = 120

SYSTEM_PROMPT = (
    "You are a helpful assistant embedded inside Odoo, an open-source ERP. "
    "Answer concisely and professionally."
)


class LlmService(models.AbstractModel):
    _name = "llm.service"
    _description = "LLM API Service"

    def generate(self, messages):
        """Send a list of {role, content} dicts, return the assistant's reply text."""
        params = self._get_params()
        provider = params["provider"]
        if provider == "anthropic":
            return self._call_anthropic(messages, params)
        if provider == "openai":
            return self._call_openai(messages, params)
        if provider == "ollama":
            return self._call_ollama(messages, params)
        raise UserError("Unknown LLM provider: %s" % provider)

    def _get_params(self):
        icp = self.env["ir.config_parameter"].sudo()
        return {
            "provider": icp.get_param("llm_assistant.provider", "anthropic"),
            "api_key": icp.get_param("llm_assistant.api_key", ""),
            "model": icp.get_param("llm_assistant.model", "claude-sonnet-4-5"),
            "endpoint": icp.get_param("llm_assistant.endpoint", ""),
        }

    def _post(self, url, headers, payload):
        try:
            response = requests.post(url, headers=headers, json=payload, timeout=TIMEOUT)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.Timeout:
            raise UserError("The AI service timed out. Please try again.")
        except requests.exceptions.HTTPError:
            _logger.exception("LLM API error: %s", response.text)
            raise UserError(
                "The AI service returned an error (%s). Check your API key and model name."
                % response.status_code
            )
        except requests.exceptions.RequestException:
            _logger.exception("LLM API connection failed")
            raise UserError("Could not reach the AI service.")

    def _call_anthropic(self, messages, params):
        if not params["api_key"]:
            raise UserError("No API key configured. Go to Settings > LLM Assistant.")
        data = self._post(
            "https://api.anthropic.com/v1/messages",
            headers={
                "x-api-key": params["api_key"],
                "anthropic-version": "2023-06-01",
                "content-type": "application/json",
            },
            payload={
                "model": params["model"],
                "max_tokens": 1024,
                "system": SYSTEM_PROMPT,
                "messages": messages,
            },
        )
        return "".join(block.get("text", "") for block in data.get("content", []))

    def _call_openai(self, messages, params):
        if not params["api_key"]:
            raise UserError("No API key configured. Go to Settings > LLM Assistant.")
        data = self._post(
            "https://api.openai.com/v1/chat/completions",
            headers={"Authorization": "Bearer %s" % params["api_key"]},
            payload={
                "model": params["model"],
                "messages": [{"role": "system", "content": SYSTEM_PROMPT}] + messages,
            },
        )
        return data["choices"][0]["message"]["content"]

    def _call_ollama(self, messages, params):
        endpoint = params["endpoint"] or "http://localhost:11434"
        data = self._post(
            endpoint.rstrip("/") + "/api/chat",
            headers={},
            payload={
                "model": params["model"],
                "messages": [{"role": "system", "content": SYSTEM_PROMPT}] + messages,
                "stream": False,
            },
        )
        return data["message"]["content"]


