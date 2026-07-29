from unittest.mock import patch

from odoo.tests.common import TransactionCase


class TestLlmConversation(TransactionCase):

    def test_message_creation(self):
        """A conversation can hold multiple messages, in order."""
        conv = self.env["llm.conversation"].create({"name": "Test chat"})
        self.env["llm.message"].create({
            "conversation_id": conv.id,
            "role": "user",
            "content": "Hello",
        })
        self.env["llm.message"].create({
            "conversation_id": conv.id,
            "role": "assistant",
            "content": "Hi there!",
        })
        self.assertEqual(len(conv.message_ids), 2)
        self.assertEqual(conv.message_ids[0].role, "user")
        self.assertEqual(conv.message_ids[1].role, "assistant")

    def test_conversation_belongs_to_creator(self):
        """A new conversation is automatically linked to the current user."""
        conv = self.env["llm.conversation"].create({"name": "Test"})
        self.assertEqual(conv.user_id, self.env.user)

    def test_cascade_delete(self):
        """Deleting a conversation also deletes its messages."""
        conv = self.env["llm.conversation"].create({"name": "Test"})
        msg = self.env["llm.message"].create({
            "conversation_id": conv.id,
            "role": "user",
            "content": "Hello",
        })
        msg_id = msg.id
        conv.unlink()
        remaining = self.env["llm.message"].search([("id", "=", msg_id)])
        self.assertFalse(remaining)

    @patch("odoo.addons.llm_assistant.models.llm_service.requests.post")
    def test_generate_calls_anthropic(self, mock_post):
        """The service builds the correct request and parses the reply, without a real API call."""
        mock_post.return_value.status_code = 200
        mock_post.return_value.json.return_value = {
            "content": [{"type": "text", "text": "Mocked reply"}]
        }
        mock_post.return_value.raise_for_status.return_value = None

        icp = self.env["ir.config_parameter"].sudo()
        icp.set_param("llm_assistant.provider", "anthropic")
        icp.set_param("llm_assistant.api_key", "fake-key-for-test")
        icp.set_param("llm_assistant.model", "claude-sonnet-4-5")

        result = self.env["llm.service"].generate(
            [{"role": "user", "content": "Hi"}]
        )
        self.assertEqual(result, "Mocked reply")
        mock_post.assert_called_once()
