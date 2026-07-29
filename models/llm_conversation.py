from odoo import fields, models


class LlmConversation(models.Model):
    _name = "llm.conversation"
    _description = "LLM Conversation"
    _order = "create_date desc"

    name = fields.Char(default="New conversation")
    user_id = fields.Many2one(
        "res.users", default=lambda self: self.env.user, required=True
    )
    message_ids = fields.One2many("llm.message", "conversation_id")


class LlmMessage(models.Model):
    _name = "llm.message"
    _description = "LLM Message"
    _order = "create_date asc"

    conversation_id = fields.Many2one(
        "llm.conversation", required=True, ondelete="cascade"
    )
    role = fields.Selection(
        [("user", "User"), ("assistant", "Assistant")], required=True
    )
    content = fields.Text(required=True)

