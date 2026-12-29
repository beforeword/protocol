'use strict'
const { words, language, selection, annotation } = require('./selection.cjs')

function register(vscode, context) {
  const { window, workspace, commands } = vscode
  for (const name of ['ask','export']) {
    context.subscriptions.push(commands.registerCommand('beforewordSelection.' + name, async () => {
      const mode = workspace.getConfiguration('beforewordSelection').get('language','auto')
      const lang = language(mode === 'auto' ? vscode.env.language : mode)
      const editor = window.activeTextEditor
      if (!editor || editor.selections.length !== 1 || editor.selection.isEmpty) {
        return window.showInformationMessage(words[lang].empty)
      }
      const text = editor.document.getText(), range = editor.selection
      try {
        const exporting = name === 'export'
        const content = exporting
          ? JSON.stringify(annotation(text, range, lang), null, 2)
          : selection(text,range).exact + '\n\n' + words[lang].question
        const draft = await workspace.openTextDocument({content, language: exporting ? 'json' : 'plaintext'})
        await window.showTextDocument(draft,{preview:false})
      } catch {
        window.showWarningMessage(words[lang].invalid)
      }
    }))
  }
}
module.exports = { register, activate: context => register(require('vscode'), context) }
