# claude-plugins

Personal Claude Code plugin marketplace.

```
/plugin marketplace add davidshi-dev/claude-plugins
/plugin install trip-planner@davidshi-dev
```

The trip-planner plugin has one skill, `trip-planner`: it makes the plan and puts it on a phone page once the plan has every fact it needs. It works from any country and in any currency that the price sources support. Lookups go to agents on cheaper models (Haiku and Sonnet).

For the Claude app (web, desktop, mobile), import the skills from this GitHub repo. To search for the best dates, also add two connectors (Settings > Connectors > Add custom connector). They are free and need no login: `https://mcp.kiwi.com` and `https://mcp.trivago.com/mcp`. Claude Code adds them with the plugin. Exact flight prices also need the Firecrawl connector.
