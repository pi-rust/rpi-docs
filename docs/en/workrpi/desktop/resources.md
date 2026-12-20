# Resources, Extensions, and Plugins

WorkrPi manages everything that can be installed into a node or project in a unified "Resource Catalog". After installing a resource, you still need to select it in the project defaults or session configuration before an agent loads it.

## Four types of resources

| Type | Purpose | Typical examples |
| --- | --- | --- |
| Package (main package, Agent Package) | A complete agent combining persistent instructions, skills, extensions, and prompt commands | `rpi-devflow`, `rpi-help`, skill domain packages |
| Skill | Documentation and script resources that an agent can consult or invoke as needed | Individual skills in `rpi-skills`, official skill domain packages |
| Extension | Adds tools or commands to rpi as a native dynamic library | `rpi-mcp-adapter`, `rpi-goal`, `rpi-web`, `rpi-node` |
| Desktop plugin (WorkrPi plugin) | Adds interface capabilities such as panels, slash commands, and toolbar entries to the WorkrPi workbench | Token Usage, Git Change Review, Agent Flow |

Manage desktop entries in **Settings → Integrations → Plugin Management**. Using a panel does not require switching the main package. Select bundled skills or extensions separately in the session. See [Using desktop plugins](/en/plugins/usage).

## Installing resources

Open "Settings → Integrations → Resource Catalog → Discover Resources" to search resources by type and category.

### Installation flow

1. Click "Install" next to a resource.
2. Choose the target node (when multiple computers are connected).
3. Choose the installation scope:
   - **Node-wide**: any project on that node can select it without specifying a project.
   - **Selected project**: install into the specified project.
4. Review the source, version, and scope, then click "Trust and install".
5. Track progress in "Download Tasks". When it completes, return to "Installed" to verify the target node, scope, and version.

Changing the node, project, scope, or version requires reviewing again. If the connection drops or the receipt is lost, refresh the installation records first to avoid installing twice.

### Installing local resources

- **Install from a node path**: In "Installed", open More actions, select the target node, and enter the resource name and path. For a Package, you can provide the package directory; for an extension, you can provide the compiled native library.
- **Import a desktop plugin TAR**: "Resource Catalog → Installed → Plugins" → "Import Plugin TAR", then choose a local archive file.
- **Import skills**: On the Skills page, import `SKILL.md` or a skill directory (including relative-path files). The executing node accepts at most 128 files and 1 MiB per skill, with `SKILL.md` encoded in UTF-8 and no larger than 64 KiB.
- **Local prompt templates**: Place schema 1 JSON manifests in `gpui-plugins` under the configuration directory and restart the window to use them, for example `/summarize` and `/test-plan`. Each manifest contains 1 to 8 `promptTemplate` entries, each no larger than 4096 bytes, with at most 32 manifests.

## Selecting resources for a project or session

Installing resources does not automatically load extensions into existing sessions.

1. Open "Settings → Integrations → Resource Configuration".
2. Choose a configuration target:
   - **Project defaults**: used by new sessions in that project.
   - **Session configuration**: expand a project and choose an existing session; affects only that session. If the session is running, wait until the task finishes before saving.
3. Verify the node and configuration target at the top of the page.
4. Select a main package first, then check skills and extensions as needed. The number next to each category name indicates how many items are selected.
5. You can search within the current category, or click "Browse packages", "Browse skills", or "Browse extensions" to go to the catalog, install items, and then click "Back to Resource Configuration" to continue editing.
6. Click "Save as project default" or "Apply to this session". To discard changes, click "Discard changes".

### Current session capabilities

Right-click a session, or click "Context" → "Current session capabilities" in the input bar:

- **View loaded items**: Expand skill, tool, and extension names. A closed session host may show only the saved selection. For local MCP, only the number of configured servers is shown; verify connection status separately.
- **Manage capabilities**: Modify the session's main package, skills, and extensions, then save and verify for them to take effect. If loading fails, check the error message, then refresh or retry.
- **Restore project defaults**: Preview the number of main packages, skills, and extensions in the project, and after confirming, restore the session's resources, tool policy, and instructions together. Models, thinking levels, project defaults, and other sessions remain unchanged.

Changes to a project's or session's default resources later are not propagated automatically to existing sessions.

## Uninstalling, updating, and checking references

- Before uninstalling, filter by type in "Installed" and check references: project defaults, existing and archived sessions, pending selections, and local plugins.
- After clearing references and saving, the node re-checks; if idle hosts still hold the extension, the node may release idle hosts first and retry.
- Removing a skill domain package removes all skills in it.
- Managed installed resources support updating and reinstalling; when the same distribution source provides a newer precompiled version, the desktop app prompts you to update.
- After updating, verify the installed version, then reload in the session as needed.

## Online resource catalog

"Discover Resources" queries the online catalog (rpi-portal) through the executing node. The catalog supports filtering by type, category, keywords, sorting, Chinese/English, and pagination.

| Resource | Installation method |
| --- | --- |
| Extension | Exact semantic version, HTTPS GitHub repository, and precompiled distribution protocol. Single dynamic libraries can be installed; extensions containing runtime sidecar files are explicitly rejected. |
| Package | Installation from a versioned release manifest. The node registers skill domain packages as Packages. |
| Skill domain package | Installed from a versioned release manifest; individual local skills can still be installed from a directory. |

"Popularity (portal order)" in the catalog is actually sorted by stars, not by download count.

### Installation pipeline

```text
Select a name, exact version, and repository in the catalog
  → Confirm the project or node-wide scope and authorize trust in native code
  → The node re-reads the single portal item's metadata and rejects identity or version drift
  → The node's own rpi fetches the precompiled resource in an isolated environment
  → Verify platform, SDK ABI, manifest, archive, and original dynamic library digests
  → Reuse the native installation transaction and resource usage leases
  → Read back the installed version for the selected scope
  → Verify the scope in "Installed", then select and save it in Resource Configuration
```

Installation completion only means the resource has been written; whether it is loaded still depends on the session configuration and "View loaded items".

### Download status and usage

"Download Tasks" shows the download, verification, installation, and read-back stages. When the node can provide a byte count, a percentage is shown.

- If "Downloaded, waiting to install" appears: the package has passed verification, but the files are still in use by a running session.
- Exit terminal or editor sessions using that project, then click "Re-check installation".
- A node-wide installation may also be affected by sessions in other projects on the same node.
- The node retries automatically for about two minutes; you can cancel while waiting.
- Do not automatically retry installation requests; read the actual status in "Installed" first.

### Download sources

The resource catalog and download sources can be overridden in "Settings → Download Network → Download and Resource URLs"; remote nodes use their own configuration. Common environment variables:

| Setting | Purpose |
| --- | --- |
| `RPI_PORTAL_URL` | Shared resource catalog root URL, default `https://rpi.bigfisharc.cn` |
| `RPI_WORK_SKILLS_PORTAL_URL` / `RPI_WORK_EXTENSIONS_PORTAL_URL` / `RPI_WORK_PACKAGES_PORTAL_URL` | Override the skills, extensions, and Package catalogs respectively |
| `RPI_CDN_BASE_URL` | Extension archive CDN, default `https://assets.bigfisharc.cn` |
| `RPI_GITHUB_DOWNLOAD_PREFIX` | GitHub release archive acceleration URL, default `https://gh-proxy.org/` |
| `RPI_WORK_UPDATE_METADATA_URL` / `RPI_WORK_UPDATE_RELEASES_URL` | WorkrPi stable release metadata and download root URLs |

When a mirror is unavailable, the node tries the selected acceleration source and then the original release address in order. For the detailed flow and security boundaries, see the repository's [Online Resource Catalog Guide](https://github.com/pi-rust/rpi-work/blob/main/docs/guides/portal-resources.zh-CN.md).

## Installing companion extensions from feature pages

Some features check for required extensions and provide an "Install extension" entry:

| Feature | Location | Required extension |
| --- | --- | --- |
| Goal mode | Settings → General → Quick Actions → Goal Mode | `rpi-goal` |
| MCP servers | Settings → Integrations → Tools & MCP → MCP Servers | `rpi-mcp-adapter` |
| Chatbot | Settings → Chatbot | `rpi-im-message` |
| Browser access | Settings → Collaboration → Browser Access | `rpi-web` |
| Local collaboration / remote nodes | Settings → Collaboration | `rpi-node` |
| Subscription sign-in | Settings → Models → Add Provider → Sign in to Subscription | `rpi-provider` |

After clicking "Install extension", verify the source, choose the node and installation scope, and click "Trust and install". You can also copy the install command, run it on the executing node, and click "Re-detect". Goal mode and MCP also need to be enabled in "Resource Configuration", then tested with a new RPI session.

## Related reading

- [Extension Catalog](/en/extensions/): Documentation and install commands for all official extensions.
- [Desktop Plugins](/en/plugins/): Official WorkrPi plugin list and development specification.
- [Agent Packages](/en/packages/): Complete agents such as `rpi-devflow` and `rpi-help`.
- [Ecosystem and Marketplace](/en/ecosystem/portal): Backend and publishing workflow for the online resource catalog.
