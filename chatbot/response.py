import json
import random
from pathlib import Path
from typing import Optional, List, Dict, Any


class ResponseGenerator:
    # generates responses based on classified intent and metric data
    
    def __init__(self, knowledge_path: str = None):
        if knowledge_path is None:
            knowledge_path = Path(__file__).parent.parent / 'knowledge' / 'metrics.json'
        
        with open(knowledge_path, 'r') as f:
            self.knowledge = json.load(f)
        
        self.metrics = self.knowledge['metrics']
        self.categories = self.knowledge['categories']
        self.greetings = self.knowledge['greetings']
        self.suggestions = self.knowledge['suggestions']
    
    def generate(self, intent: str, metric: str = None, 
                 comparison_metric: str = None, 
                 business_contexts: List[str] = None) -> Dict[str, Any]:
        # generate a response based on intent and extracted entities
        
        # returns: Dict with 'message', 'suggestions', and optional metadata
        
        if intent == 'greeting':
            return self._greeting_response()
        
        elif intent == 'help':
            return self._help_response()
        
        elif intent == 'out_of_scope':
            return self._out_of_scope_response()
        
        elif intent == 'unknown':
            return self._unknown_response()
        
        elif not metric:
            return self._no_metric_response()
        
        elif metric not in self.metrics:
            return self._metric_not_found_response(metric)
        
        elif intent == 'definition':
            return self._definition_response(metric)
        
        elif intent == 'calculation':
            return self._calculation_response(metric)
        
        elif intent == 'benchmark':
            return self._benchmark_response(metric, business_contexts)
        
        elif intent == 'comparison':
            return self._comparison_response(metric, comparison_metric)
        
        elif intent == 'why':
            return self._why_response(metric)
        
        elif intent == 'improvement':
            return self._improvement_response(metric)
        
        elif intent == 'follow_up':
            return self._follow_up_response(metric)
        
        else:
            return self._definition_response(metric)
    
    def _greeting_response(self) -> Dict[str, Any]:
        """Generate a greeting response."""
        message = random.choice(self.greetings)
        suggestions = random.sample(self.suggestions, min(4, len(self.suggestions)))
        return {
            'message': message,
            'suggestions': suggestions,
            'type': 'greeting'
        }
    
    def _help_response(self) -> Dict[str, Any]:
        """Generate a help response."""
        categories_list = []
        for cat_id, cat in self.categories.items():
            metric_names = [self.metrics[m]['name'] for m in cat['metrics'] if m in self.metrics]
            categories_list.append(f"**{cat['name']}**: {', '.join(metric_names)}")
        
        message = f"""I can help you understand financial metrics! Here's what I know about:

{chr(10).join(categories_list)}

**You can ask me:**
- **Definitions**: "What is CAC?"
- **Calculations**: "How do I calculate LTV?"
- **Benchmarks**: "What's a good gross margin for SaaS?"
- **Comparisons**: "What's the difference between ARR and MRR?"
- **Follow-ups**: Ask follow-up questions about any metric

Just type your question!"""
        
        return {
            'message': message,
            'suggestions': random.sample(self.suggestions, 4),
            'type': 'help'
        }
    
    def _out_of_scope_response(self) -> Dict[str, Any]:
        """Generate an out-of-scope response."""
        return {
            'message': "I'm specialized in financial metrics for businesses. I can't help with that topic, but I'd love to answer questions about metrics like MRR, CAC, LTV, runway, and more! 📊",
            'suggestions': random.sample(self.suggestions, 3),
            'type': 'out_of_scope'
        }
    
    def _unknown_response(self) -> Dict[str, Any]:
        """Generate a response for unknown queries."""
        return {
            'message': "I'm not quite sure what you're asking about. Could you try rephrasing? You can ask me about specific financial metrics like MRR, CAC, LTV, gross margin, and more!",
            'suggestions': random.sample(self.suggestions, 4),
            'type': 'unknown'
        }
    
    def _no_metric_response(self) -> Dict[str, Any]:
        """Generate a response when no metric is specified."""
        return {
            'message': "I'd be happy to help! Which financial metric would you like to learn about? You can ask about metrics like MRR, CAC, LTV, gross margin, runway, and more.",
            'suggestions': random.sample(self.suggestions, 4),
            'type': 'clarification'
        }
    
    def _metric_not_found_response(self, metric: str) -> Dict[str, Any]:
        """Generate a response when metric is not in knowledge base."""
        available = list(self.metrics.keys())[:5]
        available_names = [self.metrics[m]['name'] for m in available]
        
        return {
            'message': f"I don't have information about '{metric}' in my knowledge base yet. Try asking about one of these metrics:\n\n" + 
                      "\n".join([f"• {name}" for name in available_names]),
            'suggestions': random.sample(self.suggestions, 3),
            'type': 'not_found'
        }
    
    def _definition_response(self, metric: str) -> Dict[str, Any]:
        """Generate a definition response for a metric."""
        m = self.metrics[metric]
        
        message = f"""## {m['name']}

{m['definition']}

### Why It Matters
{m['why_it_matters']}

### 💡 Analogy
{m['analogies']}"""
        
        # Add related metrics as suggestions
        related = m.get('related_metrics', [])
        related_suggestions = [f"What is {self.metrics[r]['name'].split('(')[0].strip()}?" 
                              for r in related if r in self.metrics][:2]
        suggestions = [f"How do I calculate {m['name'].split('(')[0].strip()}?",
                      f"What's a good {m['name'].split('(')[0].strip()}?"] + related_suggestions
        
        return {
            'message': message,
            'suggestions': suggestions[:4],
            'type': 'definition',
            'metric': metric
        }
    
    def _calculation_response(self, metric: str) -> Dict[str, Any]:
        """Generate a calculation response for a metric."""
        m = self.metrics[metric]
        calc = m['calculation']
        
        tips_list = "\n".join([f"• {tip}" for tip in calc.get('tips', [])])
        
        message = f"""## How to Calculate {m['name']}

### Formula
```
{calc['formula']}
```

### Example
{calc['example']}

### Tips
{tips_list}"""
        
        suggestions = [
            f"What's a good {m['name'].split('(')[0].strip()}?",
            f"Why does {m['name'].split('(')[0].strip()} matter?",
        ]
        
        # Add related metric suggestions
        related = m.get('related_metrics', [])
        for r in related[:2]:
            if r in self.metrics:
                suggestions.append(f"How do I calculate {self.metrics[r]['name'].split('(')[0].strip()}?")
        
        return {
            'message': message,
            'suggestions': suggestions[:4],
            'type': 'calculation',
            'metric': metric
        }
    
    def _benchmark_response(self, metric: str, business_contexts: List[str] = None) -> Dict[str, Any]:
        """Generate a benchmark response for a metric."""
        m = self.metrics[metric]
        benchmarks = m.get('benchmarks', {})
        
        if not benchmarks:
            return {
                'message': f"I don't have specific benchmarks for {m['name']}, but I can explain how to use it effectively.",
                'suggestions': [f"How do I calculate {m['name'].split('(')[0].strip()}?"],
                'type': 'benchmark',
                'metric': metric
            }
        
        # Filter benchmarks by context if provided
        benchmark_text = ""
        if business_contexts:
            relevant_benchmarks = []
            for key, value in benchmarks.items():
                for ctx in business_contexts:
                    if ctx in key.lower() or ctx in value.lower():
                        relevant_benchmarks.append((key, value))
                        break
            
            if relevant_benchmarks:
                benchmark_text = "\n".join([f"**{k.replace('_', ' ').title()}**: {v}" 
                                           for k, v in relevant_benchmarks])
            else:
                benchmark_text = "\n".join([f"**{k.replace('_', ' ').title()}**: {v}" 
                                           for k, v in benchmarks.items()])
        else:
            benchmark_text = "\n".join([f"**{k.replace('_', ' ').title()}**: {v}" 
                                       for k, v in benchmarks.items()])
        
        # Add common misconceptions
        misconceptions = m.get('misconceptions', [])
        misconception_text = "\n".join(misconceptions[:3]) if misconceptions else ""
        
        message = f"""## {m['name']} Benchmarks

{benchmark_text}

### Watch Out For
{misconception_text if misconception_text else "No common misconceptions to note."}"""
        
        suggestions = [
            f"How do I calculate {m['name'].split('(')[0].strip()}?",
            f"What is {m['name'].split('(')[0].strip()}?",
        ]
        
        return {
            'message': message,
            'suggestions': suggestions[:4],
            'type': 'benchmark',
            'metric': metric
        }
    
    def _comparison_response(self, metric1: str, metric2: str) -> Dict[str, Any]:
        """Generate a comparison response between two metrics."""
        if metric2 not in self.metrics:
            return self._metric_not_found_response(metric2)
        
        m1 = self.metrics[metric1]
        m2 = self.metrics[metric2]
        
        message = f"""## {m1['name']} vs {m2['name']}

### {m1['name']}
{m1['definition']}

**Formula**: `{m1['calculation']['formula']}`

---

### {m2['name']}
{m2['definition']}

**Formula**: `{m2['calculation']['formula']}`

---

### Key Differences
| Aspect | {m1['name'].split('(')[0].strip()} | {m2['name'].split('(')[0].strip()} |
|--------|-----|-----|
| Category | {m1['category'].replace('_', ' ').title()} | {m2['category'].replace('_', ' ').title()} |
| Use Case | {self._get_primary_use(m1)} | {self._get_primary_use(m2)} |"""
        
        suggestions = [
            f"What's a good {m1['name'].split('(')[0].strip()}?",
            f"What's a good {m2['name'].split('(')[0].strip()}?",
            f"How do I calculate {m1['name'].split('(')[0].strip()}?",
        ]
        
        return {
            'message': message,
            'suggestions': suggestions[:4],
            'type': 'comparison',
            'metric': metric1,
            'comparison_metric': metric2
        }
    
    def _why_response(self, metric: str) -> Dict[str, Any]:
        """Generate a response about why a metric matters."""
        m = self.metrics[metric]
        
        message = f"""## Why {m['name']} Matters

{m['why_it_matters']}

### Think About It This Way
{m['analogies']}"""
        
        suggestions = [
            f"How do I calculate {m['name'].split('(')[0].strip()}?",
            f"What's a good {m['name'].split('(')[0].strip()}?",
        ]
        
        return {
            'message': message,
            'suggestions': suggestions[:4],
            'type': 'why',
            'metric': metric
        }
    
    def _improvement_response(self, metric: str) -> Dict[str, Any]:
        """Generate tips for improving a metric."""
        m = self.metrics[metric]
        
        # Generate improvement tips based on metric type and misconceptions
        tips = m['calculation'].get('tips', [])
        misconceptions = m.get('misconceptions', [])
        
        # Convert misconceptions to positive tips
        positive_tips = []
        for misc in misconceptions:
            if misc.startswith('❌'):
                # Convert negative to positive advice
                fixed = misc.replace('❌ ', '✅ Avoid: ')
                positive_tips.append(fixed)
        
        tips_text = "\n".join([f"• {tip}" for tip in tips])
        avoid_text = "\n".join(positive_tips[:3])
        
        message = f"""## Improving Your {m['name']}

### Best Practices
{tips_text if tips_text else "Focus on understanding and tracking this metric consistently."}

### Common Mistakes to Avoid
{avoid_text if avoid_text else "Track this metric regularly and benchmark against industry standards."}

### Related Metrics to Monitor
Understanding and improving {m['name'].split('(')[0].strip()} often requires looking at related metrics too."""
        
        # Suggest related metrics
        related = m.get('related_metrics', [])
        suggestions = []
        for r in related[:3]:
            if r in self.metrics:
                suggestions.append(f"What is {self.metrics[r]['name'].split('(')[0].strip()}?")
        
        suggestions.append(f"What's a good {m['name'].split('(')[0].strip()}?")
        
        return {
            'message': message,
            'suggestions': suggestions[:4],
            'type': 'improvement',
            'metric': metric
        }
    
    def _follow_up_response(self, metric: str) -> Dict[str, Any]:
        """Generate a follow-up response with more details about the last metric."""
        m = self.metrics[metric]
        
        # Provide additional details not covered in basic definition
        calc = m['calculation']
        benchmarks = m.get('benchmarks', {})
        
        benchmark_text = "\n".join([f"• **{k.replace('_', ' ').title()}**: {v}" 
                                   for k, v in list(benchmarks.items())[:3]])
        
        message = f"""## More About {m['name']}

### Quick Calculation Refresher
```
{calc['formula']}
```

### Industry Benchmarks
{benchmark_text if benchmark_text else "Benchmarks vary by industry and stage."}

### Pro Tips
{chr(10).join(['• ' + tip for tip in calc.get('tips', [])[:3]])}"""
        
        related = m.get('related_metrics', [])
        suggestions = []
        for r in related[:3]:
            if r in self.metrics:
                suggestions.append(f"What is {self.metrics[r]['name'].split('(')[0].strip()}?")
        suggestions.append(f"How do I improve {m['name'].split('(')[0].strip()}?")
        
        return {
            'message': message,
            'suggestions': suggestions[:4],
            'type': 'follow_up',
            'metric': metric
        }
    
    def _get_primary_use(self, metric_data: Dict) -> str:
        """Extract primary use case from metric data."""
        why = metric_data.get('why_it_matters', '')
        # Get first sentence
        first_sentence = why.split('.')[0] + '.' if '.' in why else why
        # Truncate if too long
        if len(first_sentence) > 60:
            first_sentence = first_sentence[:57] + '...'
        return first_sentence
    
    def get_random_suggestions(self, count: int = 4) -> List[str]:
        # get random question suggestions
        return random.sample(self.suggestions, min(count, len(self.suggestions)))
