# FinBot - Financial Metrics Educational Chatbot

A conversational chatbot that helps founders and business owners understand financial metrics in an accessible, interactive way.

![FinBot Chat Interface](docs/screenshot.png)

## Quick Start

```bash
# Clone or unzip the project
cd test_task_fin

# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run the application
python app.py
```

Then open **http://localhost:5000** in your browser.

## Supported Metrics

| Category | Metrics |
|----------|---------|
| **Revenue** | MRR, ARR, Revenue Growth Rate |
| **Profitability** | Gross Margin, EBITDA, Burn Rate |
| **Unit Economics** | CAC, LTV, LTV:CAC Ratio, Payback Period |
| **Cash Flow** | Runway, Working Capital |

## Example Questions

**Definitions:**
- "What is CAC?"
- "Explain MRR"
- "Tell me about burn rate"

**Calculations:**
- "How do I calculate LTV?"
- "Formula for gross margin"
- "How is runway calculated?"

**Benchmarks:**
- "What's a good LTV:CAC ratio?"
- "What gross margin should a SaaS have?"
- "Typical payback period"

**Comparisons:**
- "What's the difference between ARR and MRR?"
- "CAC vs LTV"
- "Compare gross margin and EBITDA"

**Follow-ups:**
- Ask "How do I improve it?" after learning about a metric
- Ask "Tell me more" for additional details

## Technical Approach

### Architecture: Hybrid Rule-Based + Semantic Matching

I chose a **rule-based system with fuzzy matching** over LLM-based approaches for several reasons:

1. **Accuracy**: Financial metrics have well-defined answers. Pre-crafted explanations ensure accuracy and pedagogical quality.

2. **Speed**: Sub-second response times (< 100ms typical). No API calls or network latency.

3. **Offline Capable**: Works without internet connection after initial load.

4. **Transparency**: Easy to audit, update, and verify the accuracy of financial information.

5. **Cost Effective**: No LLM API costs, making it sustainable for any scale.

### How It Works

```
User Question → Intent Classifier → Metric Extractor → Response Generator → Formatted Reply
                     ↓
            [definition, calculation, benchmark, comparison, follow-up]
```

1. **Intent Classification**: Regex patterns detect question types (what is, how to calculate, vs comparison, etc.)

2. **Metric Extraction**: Alias mapping + fuzzy matching identifies the referenced metric

3. **Context Tracking**: Session-based context enables follow-up questions

4. **Response Generation**: Templates format metric data into conversational markdown

### Project Structure

```
test_task_fin/
├── app.py                 # Flask application
├── requirements.txt       # Python dependencies
├── README.md             
├── knowledge/
│   └── metrics.json       # Financial metrics knowledge base
├── chatbot/
│   ├── __init__.py
│   ├── intent.py          # Intent classification
│   ├── response.py        # Response generation
│   └── context.py         # Conversation context
├── static/
│   ├── style.css          # Styling
│   └── script.js          # Frontend logic
├── templates/
│   └── index.html         # Chat interface
└── stretch_goals/         # Design documents for stretch features
```

## Design Decisions

| Decision | Rationale |
|----------|-----------|
| No LLM dependency | Consistent, fast, offline-capable responses |
| JSON knowledge base | Easy to audit, update, and extend |
| Flask over FastAPI | Simpler for this scope, faster setup |
| Vanilla JS over React | No build step, immediate usability |
| Session-based context | Enables follow-ups without persistence complexity |
| Markdown responses | Rich formatting for formulas and tables |

## Known Limitations

- **Fixed Metric Set**: Only covers 12 pre-defined metrics (extensible via JSON)
- **No Real Calculations**: Can't compute with user's actual numbers
- **English Only**: Single language support
- **No Persistence**: Conversation resets on page refresh
- **No User Profiles**: No personalization across sessions

## Stretch Goals (Design Documents)

See the `stretch_goals/` directory for detailed design plans:

1. **[Personalized Learning Path](stretch_goals/learning_path.md)** - Adaptive curriculum based on user knowledge level
## Testing

Manual testing checklist:

1. Definition: "What is CAC?" → Returns definition, importance, analogy
2. Calculation: "How do I calculate LTV?" → Returns formula, example, tips
3. Benchmark: "What's a good gross margin for SaaS?" → Returns context-aware benchmarks
4. Comparison: "ARR vs MRR" → Returns side-by-side comparison table
5. Follow-up: "Tell me more" → Expands on last discussed metric
6. Edge case: Unknown topic → Graceful fallback with suggestions
7. Response time: All queries < 1 second

## Assumptions Made

1. **Target Audience**: Non-technical founders and business owners, not finance professionals
2. **Metric Scope**: Focus on SaaS-centric metrics as primary use case
3. **Benchmark Sources**: Industry-standard ranges from common VC/SaaS benchmarks
4. **Complexity Level**: Explanations prioritize accessibility over technical depth

## Extending the Knowledge Base

To add new metrics, edit `knowledge/metrics.json`:

```json
{
  "new_metric": {
    "name": "New Metric Name",
    "category": "revenue|profitability|unit_economics|cash_flow",
    "definition": "Simple explanation...",
    "why_it_matters": "Business importance...",
    "calculation": {
      "formula": "...",
      "example": "...",
      "tips": ["..."]
    },
    "benchmarks": {...},
    "misconceptions": [...],
    "related_metrics": [...],
    "analogies": "..."
  }
}
```

Then add aliases in `chatbot/intent.py` under `METRIC_ALIASES`.

## License

MIT License - feel free to use and modify.
