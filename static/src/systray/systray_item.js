/** @odoo-module **/

import { registry } from "@web/core/registry";
import { Component, useState } from "@odoo/owl";
import { ChatWindow } from "../chat/chat_window";

export class LlmSystrayItem extends Component {
    static template = "llm_assistant.SystrayItem";
    static components = { ChatWindow };
    static props = {};

    setup() {
        this.state = useState({ open: false });
    }

    toggle() {
        this.state.open = !this.state.open;
    }
}

registry.category("systray").add("llm_assistant.systray", {
    Component: LlmSystrayItem,
});
