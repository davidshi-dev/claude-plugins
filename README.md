# claude-plugins

Personal Claude Code plugin marketplace.

```
/plugin marketplace add davidshi96/claude-plugins
/plugin install trip-planner@davidshi96
```

The trip-planner plugin has two skills: `trip-planner` makes the plan, and `trip-page` puts it on a phone page once the plan has every fact it needs.

For the Claude app (web, desktop, mobile), zip each skill folder and upload both at Customize > Skills. The zips have no agents, so the Claude app does the research and the plan check in the one chat:

```
cd plugins/trip-planner/skills && zip -r ~/Downloads/trip-planner.zip trip-planner && zip -r ~/Downloads/trip-page.zip trip-page
```
