import re
from typing import Tuple, Optional, List
from difflib import SequenceMatcher


class IntentClassifier:
    """Classifies user intents and extracts metric references."""
    
    # Intent patterns - order matters (more specific first)
    INTENT_PATTERNS = {
        'comparison': [
            r'difference\s+between\s+(.+?)\s+and\s+(.+)',
            r'(.+?)\s+vs\.?\s+(.+)',
            r'compare\s+(.+?)\s+(?:and|to|with)\s+(.+)',
            r'(.+?)\s+versus\s+(.+)',
            r'what\'?s?\s+different\s+(?:about|between)\s+(.+?)\s+and\s+(.+)',
        ],
        'calculation': [
            r'how\s+(?:do\s+(?:i|you|we)\s+)?calculate\s+(.+)',
            r'formula\s+(?:for|of|to\s+calculate)\s+(.+)',
            r'how\s+(?:is|to)\s+(.+)\s+calculated',
            r'calculate\s+(.+)',
            r'computation\s+(?:for|of)\s+(.+)',
            r'how\s+(?:do\s+(?:i|you|we)\s+)?compute\s+(.+)',
        ],
        'benchmark': [
            r'what\'?s?\s+(?:a\s+)?good\s+(.+?)(?:\s+for\s+(.+))?',
            r'target\s+(?:for\s+)?(.+)',
            r'benchmark\s+(?:for\s+)?(.+)',
            r'ideal\s+(.+)',
            r'what\s+should\s+(?:my\s+)?(.+)\s+be',
            r'healthy\s+(.+)',
            r'typical\s+(.+)',
            r'normal\s+(.+)',
            r'average\s+(.+)',
        ],
        'improvement': [
            r'how\s+(?:do\s+(?:i|you|we)\s+)?improve\s+(.+)',
            r'how\s+(?:to\s+)?(?:increase|decrease|reduce|optimize)\s+(.+)',
            r'ways?\s+to\s+improve\s+(.+)',
            r'tips?\s+(?:for|to)\s+(?:improve|better)\s+(.+)',
        ],
        'definition': [
            r'what\s+is\s+(?:a\s+|an\s+|the\s+)?(.+?)(?:\?|$)',
            r'what\'s\s+(?:a\s+|an\s+|the\s+)?(.+?)(?:\?|$)',
            r'define\s+(.+)',
            r'explain\s+(.+)',
            r'tell\s+me\s+about\s+(.+)',
            r'what\s+does\s+(.+)\s+mean',
            r'meaning\s+of\s+(.+)',
            r'^(.+?)\s+meaning(?:\?)?$',
            r'help\s+(?:me\s+)?understand\s+(.+)',
        ],
        'why': [
            r'why\s+(?:is|does|do|should)\s+(.+)\s+(?:matter|important)',
            r'why\s+(?:should\s+(?:i|we)\s+)?(?:care|track|measure)\s+(?:about\s+)?(.+)',
            r'importance\s+of\s+(.+)',
        ],
        'follow_up': [
            r'^(?:and\s+)?(?:what\s+about|how\s+about)\s+(.+)',
            r'^(?:and\s+)?(?:what|how)\s+(?:about\s+)?(?:that|this|it)',
            r'^why\??$',
            r'^how\??$',
            r'^(?:and|also)\s+(.+)',
            r'^(?:what|how)\s+(?:else|more)',
            r'^(?:tell\s+me\s+)?more(?:\s+about\s+(?:that|this|it))?(?:\?)?$',
            r'^expand\s+on\s+(?:that|this)(?:\?)?$',
        ],
    }
    
    # Metric name mappings (aliases -> canonical names)
    METRIC_ALIASES = {
        # MRR
        'mrr': 'mrr',
        'monthly recurring revenue': 'mrr',
        'monthly revenue': 'mrr',
        'recurring revenue': 'mrr',
        
        # ARR
        'arr': 'arr',
        'annual recurring revenue': 'arr',
        'yearly revenue': 'arr',
        'annual revenue': 'arr',
        
        # Growth Rate
        'growth rate': 'growth_rate',
        'growth': 'growth_rate',
        'revenue growth': 'growth_rate',
        'revenue growth rate': 'growth_rate',
        'mom growth': 'growth_rate',
        'yoy growth': 'growth_rate',
        
        # Gross Margin
        'gross margin': 'gross_margin',
        'gross margins': 'gross_margin',
        'gm': 'gross_margin',
        'margin': 'gross_margin',
        'gross profit margin': 'gross_margin',
        
        # EBITDA
        'ebitda': 'ebitda',
        'earnings before interest': 'ebitda',
        'operating profit': 'ebitda',
        
        # Burn Rate
        'burn rate': 'burn_rate',
        'burn': 'burn_rate',
        'cash burn': 'burn_rate',
        'monthly burn': 'burn_rate',
        'net burn': 'burn_rate',
        'gross burn': 'burn_rate',
        
        # CAC
        'cac': 'cac',
        'customer acquisition cost': 'cac',
        'acquisition cost': 'cac',
        'cost to acquire': 'cac',
        'cost per customer': 'cac',
        'cost of acquisition': 'cac',
        
        # LTV
        'ltv': 'ltv',
        'lifetime value': 'ltv',
        'customer lifetime value': 'ltv',
        'clv': 'ltv',
        'cltv': 'ltv',
        'customer value': 'ltv',
        
        # LTV:CAC Ratio
        'ltv cac ratio': 'ltv_cac_ratio',
        'ltv:cac': 'ltv_cac_ratio',
        'ltv/cac': 'ltv_cac_ratio',
        'ltv to cac': 'ltv_cac_ratio',
        'ltv cac': 'ltv_cac_ratio',
        'cac ltv': 'ltv_cac_ratio',
        'cac ltv ratio': 'ltv_cac_ratio',
        
        # Payback Period
        'payback period': 'payback_period',
        'payback': 'payback_period',
        'cac payback': 'payback_period',
        'cac payback period': 'payback_period',
        'time to payback': 'payback_period',
        
        # Runway
        'runway': 'runway',
        'cash runway': 'runway',
        'months of runway': 'runway',
        
        # Working Capital
        'working capital': 'working_capital',
        'working cap': 'working_capital',
        'wc': 'working_capital',
        'current capital': 'working_capital',
    }
    
    # Business context keywords
    BUSINESS_CONTEXTS = {
        'saas': ['saas', 'software', 'subscription', 'b2b saas', 'b2c saas'],
        'ecommerce': ['ecommerce', 'e-commerce', 'retail', 'online store', 'd2c', 'dtc', 'direct to consumer'],
        'marketplace': ['marketplace', 'platform', 'two-sided'],
        'b2b': ['b2b', 'enterprise', 'business to business'],
        'b2c': ['b2c', 'consumer', 'business to consumer'],
        'startup': ['startup', 'early stage', 'seed', 'pre-revenue'],
        'growth': ['growth stage', 'scaling', 'series a', 'series b'],
        'mature': ['mature', 'established', 'profitable'],
    }
    
    def __init__(self):
        # Compile patterns for efficiency
        self.compiled_patterns = {}
        for intent, patterns in self.INTENT_PATTERNS.items():
            self.compiled_patterns[intent] = [re.compile(p, re.IGNORECASE) for p in patterns]
    
    def classify(self, query: str, context_metric: str = None) -> Tuple[str, Optional[str], Optional[str], Optional[List[str]]]:
        """
        Classify the intent of a user query.
        
        Returns:
            Tuple of (intent, metric, comparison_metric, business_contexts)
        """
        query = query.strip()
        query_lower = query.lower()
        
        # Check for greetings first
        if self._is_greeting(query_lower):
            return ('greeting', None, None, None)
        
        # Check for help requests
        if self._is_help_request(query_lower):
            return ('help', None, None, None)
        
        # Check for out of scope
        if self._is_out_of_scope(query_lower):
            return ('out_of_scope', None, None, None)
        
        # Try to match patterns
        for intent, patterns in self.compiled_patterns.items():
            for pattern in patterns:
                match = pattern.search(query_lower)
                if match:
                    groups = match.groups()
                    
                    if intent == 'comparison' and len(groups) >= 2:
                        metric1 = self._extract_metric(groups[0])
                        metric2 = self._extract_metric(groups[1])
                        if metric1 and metric2:
                            contexts = self._extract_business_context(query_lower)
                            return (intent, metric1, metric2, contexts)
                    
                    elif intent == 'follow_up':
                        # Use context for follow-up questions
                        if context_metric:
                            return (intent, context_metric, None, None)
                        # Try to extract any metric mentioned
                        metric = self._extract_metric(groups[0] if groups else query)
                        if metric:
                            return ('definition', metric, None, None)
                        return (intent, None, None, None)
                    
                    else:
                        # Extract metric from matched group or full query
                        search_text = groups[0] if groups else query
                        metric = self._extract_metric(search_text)
                        
                        # If no metric found in group, search full query
                        if not metric:
                            metric = self._extract_metric(query_lower)
                        
                        contexts = self._extract_business_context(query_lower)
                        return (intent, metric, None, contexts)
        
        # Default: try to find a metric and assume definition intent
        metric = self._extract_metric(query_lower)
        if metric:
            contexts = self._extract_business_context(query_lower)
            return ('definition', metric, None, contexts)
        
        # If we have context from previous query, might be a follow-up
        if context_metric:
            return ('follow_up', context_metric, None, None)
        
        return ('unknown', None, None, None)
    
    def _extract_metric(self, text: str) -> Optional[str]:
        """Extract a metric reference from text."""
        if not text:
            return None
            
        text = text.lower().strip()
        text = re.sub(r'[?!.]', '', text)  # Remove punctuation
        
        # Direct match
        if text in self.METRIC_ALIASES:
            return self.METRIC_ALIASES[text]
        
        # Check if any alias is contained in the text
        for alias, metric in sorted(self.METRIC_ALIASES.items(), key=lambda x: -len(x[0])):
            if alias in text:
                return metric
        
        # Fuzzy matching as fallback
        best_match = None
        best_ratio = 0.6  # Minimum threshold
        
        for alias, metric in self.METRIC_ALIASES.items():
            ratio = SequenceMatcher(None, text, alias).ratio()
            if ratio > best_ratio:
                best_ratio = ratio
                best_match = metric
        
        return best_match
    
    def _extract_business_context(self, text: str) -> Optional[List[str]]:
        """Extract business context mentions from text."""
        contexts = []
        for context, keywords in self.BUSINESS_CONTEXTS.items():
            for keyword in keywords:
                if keyword in text:
                    contexts.append(context)
                    break
        return contexts if contexts else None
    
    def _is_greeting(self, text: str) -> bool:
        """Check if the query is a greeting."""
        greetings = ['hello', 'hi', 'hey', 'good morning', 'good afternoon', 
                     'good evening', 'howdy', 'greetings', 'yo', 'sup']
        text = text.strip().lower().rstrip('!.,')
        return text in greetings or text.startswith(tuple(g + ' ' for g in greetings))
    
    def _is_help_request(self, text: str) -> bool:
        """Check if the query is a help request."""
        help_patterns = [
            r'^help$',
            r'^help\s+me$',
            r'^what\s+can\s+you\s+do',
            r'^what\s+(?:do|can)\s+you\s+know',
            r'^what\s+(?:questions|topics)',
            r'^show\s+(?:me\s+)?examples?',
            r'^how\s+(?:does\s+)?this\s+work',
        ]
        for pattern in help_patterns:
            if re.match(pattern, text, re.IGNORECASE):
                return True
        return False
    
    def _is_out_of_scope(self, text: str) -> bool:
        """Check if the query is out of scope."""
        out_of_scope = [
            'weather', 'joke', 'story', 'news', 'sports', 'movie',
            'music', 'recipe', 'food', 'game', 'political', 'election'
        ]
        return any(word in text for word in out_of_scope)
