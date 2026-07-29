from odoo import http
from odoo.http import request


class LlmAssistantController(http.Controller):

    @http.route("/llm_assistant/chat", type="json", auth="user")
    def chat(self, conversation_id=None, message=""):
        env = request.env
        message = (message or "").strip()
        if not message:
            return {"error": "Empty message"}

        if conversation_id:
            conversation = env["llm.conversation"].browse(int(conversation_id))
            if not conversation.exists() or conversation.user_id != env.user:
                return {"error": "Conversation not found"}
        else:
            conversation = env["llm.conversation"].create({"name": message[:50]})

        env["llm.message"].create({
            "conversation_id": conversation.id,
            "role": "user",
            "content": message,
        })

        history = [
            {"role": m.role, "content": m.content}
            for m in conversation.message_ids[-20:]
        ]

        reply = env["llm.service"].generate(history)

        env["llm.message"].create({
            "conversation_id": conversation.id,
            "role": "assistant",
            "content": reply,
        })

        return {"conversation_id": conversation.id, "reply": reply}
