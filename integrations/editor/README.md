# beforeword · One selection in an editor

[Русский](README.ru.md) · [Sample input](example.json) · [Web Annotation](example.jsonld)

Select one passage in plain text, Markdown, source HTML, code or another text buffer. Ask a question about the selection or export a Web Annotation. Both operations run locally and require an explicit command. The question is fixed for the chosen language. No learned word becomes what it names. This includes beforeword and every word in the question. The tool gives no verdict on truth, falsehood or whether an action took place.

## VS Code and Cursor

Start at the repository root. Use one command with the desktop editor’s CLI on PATH and a build that supports extension development hosts.

```sh
code --extensionDevelopmentPath="$PWD/integrations/editor"
cursor --extensionDevelopmentPath="$PWD/integrations/editor"
```

In the new window open a text file. For example, type `🐚 beforeword` and select just `beforeword`. Right-click the selection or search the Command Palette for **beforeword**.

- **Ask about the selection** opens the passage and the question in a new, unsaved plain-text document.
- **Export selection as Web Annotation** opens a new, unsaved JSON document. Use Save As with the extension `.jsonld` if you want a file.

The original stays unchanged. For a second command return to the original and select the passage again. Set `"beforewordSelection.language": "ru"` or `"en"` in editor settings. The default `"auto"` uses the UI locale with English as fallback.

The desktop extension uses [the shared module](selection.cjs) directly. There is no build, package installation or background service. Compatibility depends on the editor's extension host and local CLI. The automated checks exercise the command handlers with a mock editor and run the language server in real child processes.

## Command line

Use Node.js 22 or later, offline. Run from the repository root.

```sh
node integrations/editor/check.mjs
node integrations/editor/export.mjs < integrations/editor/example.json
node integrations/editor/server.mjs
```

The second command writes JSON-LD to stdout. Its input is a UTF-8 JSON object with `text`, a nonempty LSP `range`, and optional `language` (`en` or `ru`). The last command waits for LSP frames on stdin. Close the input to stop a manual launch.

## LSP 3.17 over stdio

For example, configure Neovim with the local server's absolute path. Invoke the action in characterwise Visual mode.

```lua
vim.api.nvim_create_autocmd('FileType', {
  pattern = {'text', 'markdown', 'html', 'javascript', 'python'},
  callback = function(ev)
    vim.lsp.start({
      name = 'beforeword-selection',
      cmd = {'node', '/absolute/path/to/integrations/editor/server.mjs'},
      root_dir = vim.fn.getcwd(),
      init_options = {language = 'en'},
    })
    vim.keymap.set('x', '<leader>b', vim.lsp.buf.code_action, {buffer = ev.buf})
  end,
})
```

The server accepts full or incremental document synchronization. It uses UTF-16 positions, zero-based lines and exclusive ends. A client can set `initializationOptions.language` to `en` or `ru`, or supply `locale`. Only the provided range is available to the server. Use a client that sends the real selection. Empty ranges, automatic requests and requests restricted to other kinds return no commands.

1. Call `textDocument/codeAction` with the selection, `context.diagnostics: []` and `context.triggerKind: 1`.
2. Pass the chosen command and its returned arguments to `workspace/executeCommand`. One-use handles expire on edits, close or eviction from the last 256 handles.
3. `beforeword.question` emits `window/showMessage`. `beforeword.export` returns the JSON-LD object to the client. Some generic clients discard command results. Use the desktop extension or CLI to obtain a file in that case.

There are no edits, automatic diagnostics or workspace scans. Input frames are limited to 32 MiB. For a malformed edit, reopen the document to restore synchronization.

## Coordinates and privacy

The source is the exact **plain-text snapshot of the editor buffer**. HTML tags, entities, Markdown delimiters and code remain literal. This identifies the source text, not a rendered page. Editors may already have converted line endings or removed an initial BOM. The CLI preserves such characters when present in the JSON string.

The source ID is an [ni URI](https://www.rfc-editor.org/rfc/rfc6920) over SHA-256 of the snapshot’s UTF-8 bytes. Moving the file keeps this ID. An edit changes it. A deterministic UUIDv8 identifies the annotation payload. No local URI, filename, author, timestamp, prefix or suffix is added. The quote exposes exactly the selection, including any sensitive text it contains. A content digest can identify identical documents. Review the JSON before sharing.

Both selectors address the same logical range. The quote is exact. The position counts Unicode scalar values from zero, excluding the end. CRLF contributes two scalar values. A supplementary character takes two UTF-16 units and one scalar. No normalization changes combining marks. Select complete grapheme clusters where possible. In the sample, line 1 columns 5–15 select positions 8–18 in the source. The position disambiguates repeated quotes. The JSON-LD context is a reference string. None of these tools fetches it.

[Microsoft LSP 3.17](https://microsoft.github.io/language-server-protocol/specifications/lsp/3.17/specification/) · [Web Annotation selectors](https://www.w3.org/TR/annotation-model/#text-quote-selector) · [VS Code API](https://code.visualstudio.com/api/references/vscode-api) · [Neovim LSP](https://neovim.io/doc/user/lsp)
