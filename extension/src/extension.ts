import * as vscode from 'vscode';
import fetch from 'node-fetch';

export function activate(context: vscode.ExtensionContext) {
  const disposable = vscode.commands.registerCommand('autoTest.generate', async () => {
    const editor = vscode.window.activeTextEditor;
    if (!editor) {
      vscode.window.showInformationMessage('Open a file to generate tests');
      return;
    }

    const code = editor.document.getText();
    const lang = editor.document.languageId || 'unknown';

    try {
      const resp = await fetch('http://127.0.0.1:8000/analyze', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ lang, code })
      });

      if (!resp.ok) {
        const txt = await resp.text();
        throw new Error(`Backend error: ${txt}`);
      }

      const data = await resp.json() as {
        tests_generated: number;
        passed: number;
        failed: number;
        coverage: number;
        language: string;
      };
      vscode.window.showInformationMessage(`Generated ${data.tests_generated} tests — ${data.passed} passed — coverage ${data.coverage}%`);
    } catch (err: any) {
      vscode.window.showErrorMessage('Failed to generate tests: ' + (err?.message || String(err)));
    }
  });

  context.subscriptions.push(disposable);
}

export function deactivate() {}
