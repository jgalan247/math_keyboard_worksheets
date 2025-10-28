# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Interactive Math Revision Platform for UK curriculum students (KS3/KS4). Pure static website using vanilla JavaScript, KaTeX for LaTeX rendering, and MathLive for interactive math input. Zero build process - all dependencies via CDN.

**Architecture:** Client-side only, JSON-driven worksheet system with arcade-style UI.

**Two interfaces:**
1. **Math Arcade** (index.html, arcade.html) - Worksheet gallery
2. **Worksheet Player** (worksheet.html?id=worksheet-name) - Interactive problem solver

**Deployment:** DigitalOcean App Platform, serves `/public/` directory (mirrors root structure). Config: `.do/app.yaml`

## Core Data Flow

Understanding the cross-component flow is critical for modifications:

1. **URL → Worksheet Loading:**
   ```
   worksheet.html?id=quadratic-demo
   → worksheet-loader.js:loadWorksheet()
   → fetch('/worksheets/quadratic-demo.json')
   → renderQuestion() for each question
   ```

2. **Question Rendering (Method-Based Branching):**
   ```
   marking.method: "solution_set" + answer.roots: [x1, x2]
   → mathlive-handler.js:createDualFieldQuestion()
   → generates x₁ and x₂ input fields with synchronized keyboard

   All other marking methods
   → createMathField()
   → single MathLive field
   ```

   **Critical:** The presence of `answer.roots` array + `marking.method: "solution_set"` triggers dual-field UI automatically.

3. **Answer Validation Chain:**
   ```
   Click "Check" button
   → worksheet-loader.js:checkAnswer(index)
   → mathLiveHandler.getValue() (retrieves LaTeX from field(s))
   → AnswerChecker.check(latex, correctAnswer, method, tolerance)
   → mathlive-handler.js:applyFeedback() (sets .correct/.incorrect CSS)
   ```

## Key Architecture Components

**js/worksheet-loader.js** - Core orchestrator
- Global state: `currentWorksheet`, `studentAnswers`, `questionStatus`
- Manages entire worksheet lifecycle: load → render → validate → submit
- Progress tracking via status badges and progress bar

**js/mathlive-handler.js** - MathLive field manager
- Registry pattern: `Map<fieldId, MathfieldElement>`
- Registers 6 custom keyboards globally: KS3/KS4, Algebra, Quadratic, Calculus, Inequalities, Basic
- Special handling: Dual-field mode for quadratic equations (synchronized keyboard toggles)
- Visual feedback: Applies CSS classes to `<math-field>` elements

**js/answer-checker.js** - Validation engine
- 5 marking methods with LaTeX parsing:
  - `solution_set`: Validates unordered roots (quadratics) - **triggers dual fields**
  - `fraction_equivalence`: Decimal comparison with 0.02 tolerance
  - `numeric_equal`: Numeric with configurable tolerance
  - `solution_pair`: (x,y) coordinate validation
  - `exact`: Normalized LaTeX string matching
- Falls back to `answer.alt` array if primary fails

## Worksheet JSON Schema

```json
{
  "id": "unique-id",  // Must match filename (without .json)
  "title": "Worksheet Title",
  "topic": "Topic Name",
  "grade": "KS3|KS4 Foundation|KS4 Higher",
  "difficulty": "easy|medium|difficult",
  "estimatedTime": 15,
  "questions": [
    {
      "prompt_latex": "\\text{Question with } \\frac{LaTeX}{notation}",
      "answer": {
        "exact_latex": "1",      // For exact/numeric/fraction methods
        "roots": [2, 3],         // For solution_set (TRIGGERS DUAL FIELDS)
        "pair": [2, 3],          // For solution_pair method
        "alt": ["1.0", "1/1"]    // Alternative acceptable answers
      },
      "marking": {
        "method": "solution_set|fraction_equivalence|numeric_equal|solution_pair|exact",
        "tolerance": 0.01
      },
      "meta": {
        "coefficients": { "a": 1, "b": -5, "c": 6 },  // Enables auto-compute button
        "subtopic": "string",
        "difficulty": "easy|medium|difficult"
      }
    }
  ]
}
```

**Critical Decision Point:** `marking.method: "solution_set"` + `answer.roots` array automatically creates dual input fields (x₁, x₂) instead of single field.

## Testing & Development

**Local testing:**
```bash
# Serve root directory with any static server (or open HTML directly)
python3 -m http.server 8000
# Open: http://localhost:8000/worksheet.html?id=quadratic-equations-compute-demo
```

**Quick feature test:** `worksheet.html?id=quadratic-equations-compute-demo` has all features (dual fields, auto-compute, keyboards)

**Adding worksheets:**
1. Create `/worksheets/your-worksheet.json` following schema
2. Test at `worksheet.html?id=your-worksheet`
3. Copy changed files to `/public/` for deployment (or deploy root directly)

**Extending marking methods:**
- Add case to `AnswerChecker.check()` switch in `js/answer-checker.js`
- Implement static method with signature: `check{MethodName}(studentAnswer, correctAnswer, tolerance)`
- Use helpers: `parseNumeric()`, `parseFraction()` for LaTeX parsing
- Return `{correct: boolean, message: string}`

**Customizing keyboards:**
- Edit methods in `js/mathlive-handler.js` (e.g., `createKS3KS4Keyboard()`)
- Each returns `{label, tooltip, rows: []}`
- Button format: `{class, latex, label}` or `'[7]'` for digits
- Docs: https://cortexjs.io/mathlive/guides/virtual-keyboards/

## Technical Implementation Details

**LaTeX Parsing Strategy:**
- MathLive fields output LaTeX (e.g., `\frac{3}{4}`)
- `answer-checker.js` normalizes both LaTeX and text formats (`3/4`)
- Whitespace stripped, notation standardized before comparison

**Dual-Field Quadratic System:**
- `createDualFieldQuestion()` creates two separate MathfieldElement instances
- Both share keyboard toggles (3 buttons per question)
- Validation in `handleDualFieldAnswer()` checks both simultaneously
- Both fields receive same visual feedback (.correct/.incorrect)

**Auto-Compute Implementation:**
- Triggered by presence of `meta.coefficients: {a, b, c}`
- Calculates discriminant Δ = b² - 4ac
- Applies quadratic formula: x = (-b ± √Δ) / 2a
- Populates x₁ and x₂ fields (does NOT auto-check)

**Styling Architecture:**
- Arcade theme: "Press Start 2P" font, purple gradient (#667eea → #764ba2), gold accents (#FFD700)
- MathLive feedback: `.correct` (green #10b981) / `.incorrect` (red #ef4444) borders
- Tailwind CSS via CDN with inline overrides in index.html

## Debugging

**Browser console logs:**
- `mathlive-handler.js`: Field creation, getValue() calls, applyFeedback()
- `worksheet-loader.js`: JSON fetch, question rendering, validation results

**DevTools inspection:**
- `<math-field>` elements show LaTeX value attribute
- `window.mathVirtualKeyboard.layouts` shows registered keyboards
- Global state: `currentWorksheet`, `studentAnswers`, `questionStatus`

## Dependencies

All loaded via CDN (no build process):
- Tailwind CSS (latest)
- KaTeX v0.16.9
- MathLive (latest from unpkg.com)

Works with any static web server or file:// protocol.
