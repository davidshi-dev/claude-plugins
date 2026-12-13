# claude-plugins

Personal Claude Code plugin marketplace.

```
/plugin marketplace add davidshi96/claude-plugins
/plugin install trip-planner@davidshi96
```

For the Claude app (web, desktop, mobile), zip the skill folder and upload it at Customize > Skills. The zip has no agents, so the Claude app does the research and the plan check in the one chat:

```
cd plugins/trip-planner/skills && zip -r ~/Downloads/trip-planner.zip trip-planner
```
