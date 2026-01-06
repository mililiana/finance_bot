class ConversationContext:
    # maintains conversation state for a user session
    
    def __init__(self):
        self.last_metric = None
        self.last_intent = None
        self.history = []
        self.max_history = 10
    
    def update(self, metric: str = None, intent: str = None, query: str = None, response: str = None):
        # update context with latest interaction
        if metric:
            self.last_metric = metric
        if intent:
            self.last_intent = intent
        
        if query and response:
            self.history.append({
                'query': query,
                'response': response,
                'metric': metric,
                'intent': intent
            })
            # Keep only last N interactions
            if len(self.history) > self.max_history:
                self.history = self.history[-self.max_history:]
    
    def get_last_metric(self) -> str:
        # get the last discussed metric for follow-up questions
        return self.last_metric
    
    def get_last_intent(self) -> str:
        # get the last intent type
        return self.last_intent
    
    def clear(self):
        # reset the conversation context
        self.last_metric = None
        self.last_intent = None
        self.history = []
    
    def get_context_summary(self) -> str:
        # get a summary of recent context for debugging
        return f"Last metric: {self.last_metric}, Last intent: {self.last_intent}, History length: {len(self.history)}"
