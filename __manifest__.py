{
    "name": "LLM Assistant",
    "version": "19.0.1.0.0",
    "category": "Productivity",
    "summary": "AI chat assistant powered by an LLM",
    "author": "Yassine",
    "license": "LGPL-3",
    "depends": ["base", "web", "base_setup"],
    "data": [
        "security/ir.model.access.csv",
        "views/res_config_settings_views.xml",
    ],
    "assets": {
        "web.assets_backend": [
            "llm_assistant/static/src/**/*",
        ],
    },
    "installable": True,
    "application": True,
}

