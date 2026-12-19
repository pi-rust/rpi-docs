# Blog Writing Assistant blog-writer

Blog Writing Assistant is a commercial Agent product in the `rpi-agents` repository (current version 1.0.1). It is aimed at authors who have an idea or source material and want an article directly: give it a single topic prompt and it starts drafting; when you provide the audience, goal, length, and factual material, it structures the article accordingly. It outputs Markdown body text for the author to review and publish.

[GitHub Repository](https://github.com/pi-rust/rpi-agents) · [WorkrPi Writing Workbench](#workrpi-writing-workbench) · [Standalone Client](#standalone-client)

## Three Delivery Forms

| Form | Best For | How to Get |
| --- | --- | --- |
| WorkrPi writing panel | Writing in the desktop workbench, inserting a draft and then editing and sending it manually | Import the `blog-writer-studio-1.0.1.tar` plugin from the ZIP downloaded on the Home product details page |
| Standalone client `blog-writer-1.0.1.pyz` | Command-line writing, research, and illustrated export | Same ZIP as above, or build with `python3 scripts/build_agent.py blog-writer` |
| Native Agent Package | Connecting to Package-capable JSONL RPC clients | The `package/` directory in the plugin TAR or ZIP |

When downloading the delivery ZIP from the Home product details page, verify the SHA-256 shown on the page first, then extract it into a new directory. The model may be provided remotely and incur fees; confirm first that your material can be given to the current model for processing.

## WorkrPi Writing Workbench

1. In WorkrPi, open "Settings → Integrations → Resource Catalog → Installed → Plugins" and import `blog-writer-studio-1.0.1.tar`.
2. Verify the `desktop.insertDraft` permission and the bundled primary package, then confirm installation.
3. Select a local project; in the conversation's "Resource Configuration", select the primary package `blog-writer-desktop-v1-0-1` and set persistent instructions to `prompts/system.md`; no additional tools are needed.
4. Start a new conversation and open the panel from "Write Blog" in the input area or "Blog Writing" on the right.
5. Enter a topic or an existing article, check the preview, then insert the draft. The panel does not send automatically.

- The panel requests only the `desktop.insertDraft` permission, uses only the text you paste, and does not read local profiles or conversation history.
- Drafts are limited to 4096 UTF-8 bytes.
- If no acknowledgement arrives after 8 seconds, the button re-enables; the draft may already have been inserted, so check the input area before retrying manually.
- Online research and illustrated export are handled by the standalone client, not the panel.

## Standalone Client

Open a terminal in the extracted directory. You need Python 3.10+ and rpi version 1.1.1 with a configured model, and `rpi` must be on `PATH`. At runtime it imports the built-in package in a temporary project, disables project context and all model tools, and does not modify the global configuration.

```sh
python3 blog-writer-1.0.1.pyz --check
python3 blog-writer-1.0.1.pyz --brief 'Explain the Git staging area to beginners'
python3 blog-writer-1.0.1.pyz --mode outline --file notes.md
python3 blog-writer-1.0.1.pyz --mode revise --file draft.md --guidance 'Keep my opening paragraph'
```

- Input files must be UTF-8; each run uses a separate session; the article is written to standard output.
- The client sets a 150-second wait limit for the rpi session; on timeout it terminates this subprocess and does not automatically resend. The model service may already have received the request, so check the call log first.
- When using RPC directly, each command argument is limited to 4096 UTF-8 bytes; the local client switches to a `prompt` request when exceeded, and returns an error without sending if the expanded request exceeds 32768 bytes.

### Four Writing Modes

| Mode | Input | Output |
| --- | --- | --- |
| `blog` (default) | `brief` | Writes a complete blog post from a topic, notes, or an approved outline |
| `outline` | `brief` | Working title, reader questions, section-by-section material, and items still needing evidence |
| `research` | `brief`, `sources` | Checks claims against numbered source texts; the client validates and generates Markdown with citations |
| `revise` | `draft`, optional `guidance` | Reorganizes according to feedback and rechecks data before delivering a revision |

```sh
python3 blog-writer-1.0.1.pyz --mode outline --file notes.md
python3 blog-writer-1.0.1.pyz --mode revise --file draft.md --guidance "Condense section 2"
python3 blog-writer-1.0.1.pyz --brief "$(cat brief.md outline.md)"
```

### Local Author Profiles

The client uses local statistical rules to analyze person, sentence length, subheadings, heading phrasing, example usage, and formatting across two or more Chinese-language manuscripts, and identifies common connectives. It does not save the original sample text, filenames, or the complete word list. The statistics are only writing-preference suggestions and cannot guarantee reproduction of a personal style. Each sample is limited to 1 MiB and must contain at least 60 characters after removing code blocks and similar material.

```sh
python3 blog-writer-1.0.1.pyz profile create myvoice a.md b.md
python3 blog-writer-1.0.1.pyz profile list
python3 blog-writer-1.0.1.pyz profile show myvoice
python3 blog-writer-1.0.1.pyz profile edit myvoice --title 'Use questions as headings' --avoid 'empower'
python3 blog-writer-1.0.1.pyz profile prompt myvoice
python3 blog-writer-1.0.1.pyz --profile myvoice --brief 'Explain why version control matters'
python3 blog-writer-1.0.1.pyz profile delete myvoice
```

- Saved by default in `~/.blog-writer/profiles`; use `BLOG_WRITER_PROFILES` to point to a dedicated directory.
- Only inferred preferences and manually edited fields are saved; manually entered preferences are stored in plain text, so do not include secrets.
- When `--profile` is specified, preferences are sent to the model with the request.
- Compatible with the strict eight-field format of 1.0.0; the first edit upgrades it to the new format identifier.

### Research and Citations

```sh
python3 blog-writer-1.0.1.pyz --mode research --engine mdn --query Cache-Control
python3 blog-writer-1.0.1.pyz --mode research \
  --source https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Cache-Control \
  --brief 'Clearly explain the difference between no-cache and no-store to website maintainers.'
```

- Only the `--query` content is sent to the selected search service (Bing RSS by default, or the optional MDN English index); the writing brief, final URLs, and extracted text are sent to the current model. Do not submit internal links, signed links, customer private data, or secrets.
- At most 3 sources per run; HTTPS on standard ports over public IPv4 only; at most 1 MiB per page; at most 3 redirects; HTML and plain text only; no script execution and no PDFs or login pages.
- Numbered markers such as `[S1]` in the body must correspond to fetched sources, and each marker needs 1–3 short excerpts of 10–160 characters in the original language. The client verifies verbatim whether each excerpt comes from the corresponding passage, then generates standalone Markdown links.
- If data is insufficient, the format is invalid, or excerpts do not match, the client reports an error and exits non-zero; you can use a more direct `--source` instead.
- Verbatim matching only verifies excerpt provenance; source authority, context, and inferences still require manual confirmation by the author.

### Illustrated Delivery

After installing the optional dependencies, you can lay out a manuscript offline as an illustrated page (no model or rpi required):

```sh
python3 -m pip install -r requirements-layout.txt
python3 blog-writer-1.0.1.pyz --mode layout --file article.md --output-dir my-post
```

While drafting, you can also add `--output-dir <new directory>` after `blog`, `research`, or a full-article `revise`. Generated files:

| File | Contents |
| --- | --- |
| `article.md` | Original body text with relative paths to automatically generated images inserted |
| `cover.png` | 1200×630 title cover |
| `images/sections.svg` | Reading path when there are 2–8 top-level second-level headings |
| `images/comparison.png` | Horizontal bar chart generated from the first qualifying numeric table |
| `references.md` | Copied from the references section to the end of the document |
| `preview.html` | Single-file preview page with embedded images and raw HTML disabled |

- Chinese rendering prefers system Chinese fonts; if none is found, specify a TTF/TTC with `--font`.
- `layout` is a local client operation and does not invoke rpi or a model; rendering is unavailable if you only install the Package ZIP.
- When `--output-dir` is specified during writing, the model reply is first saved to `blog-recovery-*.md` next to the output directory, deleted after layout succeeds, and if layout fails the message tells you where to find the recovery draft.
- Images you supply yourself are not copied into the output directory; check the paths before publishing.

## Native Agent Package Integration

The `rpi-package.json` in the package's `package/` directory explicitly maps three skills—structure design, in-depth revision, and source verification—to persistent instructions. After a Package-capable JSONL RPC client loads the package, it can send:

```json
{"id":4,"type":"invoke_package_command","command":"blog","args":{"brief":"Write a blog post for designers explaining how to use screenshots to illustrate an interaction improvement."}}
```

Wait for `agent_settled` with the same `requestId` and read `finalText`. When only the ZIP is installed, `research` requires the caller to provide `brief` and `sources` strings (each source starts with `[S1] https://…`, with the body text on the next line) and to verify the evidence.

## Development and Checks

In the `rpi-agents` repository root:

```sh
python3 -m unittest discover -s tests -v
python3 scripts/build_agent.py blog-writer
python3 scripts/build_agent.py blog-writer
python3 scripts/write_blog.py --check
```

- The first command runs offline checks only; layout tests are skipped when illustrated-layout dependencies or default Chinese fonts are missing.
- The second command builds local artifacts to `dist/blog-writer/1.0.1/`.
- The third command checks temporary installation, startup, commands, instruction summary, and permissions without sending a writing request.

For live model evaluations and examples, see `agents/blog-writer/evaluations/` and `agents/blog-writer/examples/` in the repository. For complete release notes, see [BLOG_WRITER_RELEASE.md](https://github.com/pi-rust/rpi-agents/blob/main/docs/BLOG_WRITER_RELEASE.md).
