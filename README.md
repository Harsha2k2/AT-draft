
# Auto Test Multilang

**An AI-powered VS Code extension and backend that automatically generates and runs unit tests for Python, Java, and JavaScript using next-token prediction models.**

## Features
- Generate unit tests for Python (pytest), Java (JUnit), and JavaScript (Jest) automatically.
- Uses CodeBERT/CodeT5 for code understanding and test suggestion.
- Computes coverage and shows pass/fail results instantly.
- Seamless integration with VS Code.

## How It Works
1. **Open a code file** in VS Code (Python, Java, or JavaScript).
2. **Run the command** `Auto Test: Generate` from the Command Palette.
3. The extension sends your code to the backend API.
4. The backend:
   - Detects the language
   - Uses an AI model to predict next tokens and infer function intent
   - Generates test cases in the appropriate syntax
   - Runs the tests in a sandbox and measures coverage
5. **Results** are shown in a popup: number of tests, pass/fail, coverage.

## Quick Start
1. **Install dependencies**
   ```bash
   cd auto-test-multilang
   pip install -r backend/requirements.txt
   npm install --prefix extension
   npm run build --prefix extension
   ```
2. **Start the backend server**
   ```bash
   uvicorn backend.server:app --reload --host 127.0.0.1 --port 8000
   ```
3. **Open VS Code** and load the extension project.
4. **Run the command** `Auto Test: Generate` on any code file.

## Example
```python
def factorial(n):
    if n == 0:
        return 1
    return n * factorial(n - 1)
```
**Result:**
- 3 tests generated
- 3 passed
- Coverage: 95%

## Advanced Usage
- Works for Java and JavaScript files as well.
- Can be extended to more languages.
- Use `curl` to test backend directly:
  ```bash
  curl -X POST http://127.0.0.1:8000/analyze -H "Content-Type: application/json" -d '{"lang": "python", "code": "def add(a, b): return a + b"}'
  ```

## Publishing the Extension
1. Update `publisher` in `extension/package.json`.
2. Install `vsce`:
   ```bash
   npm install -g vsce
   ```
3. Package and publish:
   ```bash
   vsce package
   vsce publish
   ```

## Folder Structure
```
auto-test-multilang/
├─ extension/             # VS Code Extension (TypeScript)
│  ├─ src/extension.ts
│  ├─ package.json
│  └─ out/
├─ backend/
│  ├─ server.py           # FastAPI backend
│  ├─ models/code_model.py
│  ├─ generators/
│  │   ├─ python_generator.py
│  │   ├─ java_generator.py
│  │   ├─ js_generator.py
│  ├─ runners/
│  │   ├─ python_runner.py
│  ├─ utils/language_detector.py
│  └─ requirements.txt
└─ README.md
```

## License
MIT
