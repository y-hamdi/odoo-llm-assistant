/** @odoo-module **/

import { Component, useState, useRef, onMounted } from "@odoo/owl";
import { rpc } from "@web/core/network/rpc";

export class ChatWindow extends Component {
    static template = "llm_assistant.ChatWindow";
    static props = { onClose: Function };

    setup() {
        this.state = useState({
            messages: [],
            input: "",
            loading: false,
            conversationId: null,
        });
        this.inputRef = useRef("input");
        this.scrollRef = useRef("scroll");
        onMounted(() => this.inputRef.el?.focus());
    }

    scrollToBottom() {
        const el = this.scrollRef.el;
        if (el) {
            el.scrollTop = el.scrollHeight;
        }
    }

    async send() {
        const text = this.state.input.trim();
        if (!text || this.state.loading) {
            return;
        }
        this.state.messages.push({ role: "user", content: text });
        this.state.input = "";
        this.state.loading = true;
        this.scrollToBottom();
        try {
            const result = await rpc("/llm_assistant/chat", {
                conversation_id: this.state.conversationId,
                message: text,
            });
            if (result.error) {
                this.state.messages.push({ role: "assistant", content: "⚠️ " + result.error });
            } else {
                this.state.conversationId = result.conversation_id;
                this.state.messages.push({ role: "assistant", content: result.reply });
            }
        } catch (e) {
            this.state.messages.push({
                role: "assistant",
                content: "⚠️ " + (e.data?.message || e.message || "Error"),
            });
        } finally {
            this.state.loading = false;
            this.scrollToBottom();
        }
    }

    onKeydown(ev) {
        if (ev.key === "Enter" && !ev.shiftKey) {
            ev.preventDefault();
            this.send();
        }
    }
}
