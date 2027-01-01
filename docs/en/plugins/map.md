---
description: Locate WorkrPi plugin slots on a desktop diagram and check scopes, panel APIs, background permissions and example manifests.
aside: false
pageClass: plugin-map-page
---

<script setup>
import PluginMap from '../../.vitepress/theme/plugin-map/PluginMap.vue'
</script>

# WorkrPi Plugin Extension Map

Select a numbered region or search for an API to check where a plugin can appear and which permissions it needs. This map covers WorkrPi development snapshot `198acb84`. Your installed version may differ.

<PluginMap />

## Find a composer entry {#walkthrough}

1. In **Workspace**, select **07 Composer and send** and open `composer.actions`. Expand the `example.completions` manifest excerpt to see how `openPanel` opens the `choices` panel.
2. To append text to a draft, search for `desktop.insertDraft` and check its request type and permissions. Adding a button grants no write access. The user decides when to send.
3. Declare the action using the [panel call example](./authoring.md#panel-call), then check installation and grants in [Using desktop plugins](./usage.md).

## Coverage {#scope}

Adapted from WorkrPi’s `workrpi-plugin-map.html`. All four desktop diagrams use a simulated project and session. Repository paths and line numbers refer to the local `main` snapshot identified as `198acb84` by the source. Search runs in the browser without connecting to your desktop.

- The 277 unique `UiSlot` names include 82 native component slots and 6 interactive panel slots. Compatibility aliases count once.
- The map lists 152 standard panel APIs and 21 background permission entries separately. Check individual APIs for `background.host.*` project worker mappings. Panel and worker permissions require separate grants.
- The checklist covers 144 items in eight groups, plus 45 UI candidates. Some require a separate example, manual steps or mobile authorization. Candidates may reuse existing slots.
- The 38 examples come from the WorkrPi repository’s `examples` directory. See the [plugin catalog](./catalog.md) for distributed plugins.
