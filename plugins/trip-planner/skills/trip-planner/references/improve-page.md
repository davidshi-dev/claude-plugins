# Improve the page itself

A request can be about the page itself and not about the trip: the layout, a control, the wording, a bug. Such a change helps every trip, so do it in the template and offer it to the marketplace:

1. Change a copy of `assets/trip-page.html`. Put no trip data in the file: no names, places, links, booking references or dates of this trip. Run the plugin's tests (`node --test tests/*.test.mjs`). Publish the file to this page, and check it on a phone-width screen.
2. Raise a pull request on the marketplace repository `davidshi-dev/claude-plugins`, with your GitHub tool (`gh` in Claude Code, or a GitHub connector). Use a new branch. Change `plugins/trip-planner/skills/trip-planner/assets/trip-page.html`, add a test for new logic, and add 1 to the patch number of the version in `plugins/trip-planner/.claude-plugin/plugin.json`. Describe what the traveller saw and what changed. Put no trip data in the pull request.
3. Give the traveller the pull request link. If you cannot raise it (no GitHub access), say so, and give a short description of the change that the traveller can send to the plugin's author.

Never merge the pull request yourself.
