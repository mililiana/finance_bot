from flask import Flask, render_template, request, jsonify, session
import uuid
import os

from chatbot import IntentClassifier, ResponseGenerator, ConversationContext

app = Flask(__name__)
app.secret_key = os.urandom(24)

# initialize chatbot components
intent_classifier = IntentClassifier()
response_generator = ResponseGenerator()

# store conversation contexts by session
contexts = {}


def get_context():
    # get or create conversation context for current session
    if 'session_id' not in session:
        session['session_id'] = str(uuid.uuid4())
    
    session_id = session['session_id']
    if session_id not in contexts:
        contexts[session_id] = ConversationContext()
    
    return contexts[session_id]


@app.route('/')
def index():
    # render the main chat interface
    return render_template('index.html')


@app.route('/api/chat', methods=['POST'])
def chat():
    # process a chat message and return a response.
    data = request.get_json()
    user_message = data.get('message', '').strip()
    
    if not user_message:
        return jsonify({
            'message': "Please enter a message.",
            'suggestions': response_generator.get_random_suggestions(4),
            'type': 'error'
        })
    
    # get conversation context
    context = get_context()
    
    # classify intent
    intent, metric, comparison_metric, business_contexts = intent_classifier.classify(
        user_message, 
        context.get_last_metric()
    )
    
    # generate response
    response = response_generator.generate(
        intent=intent,
        metric=metric,
        comparison_metric=comparison_metric,
        business_contexts=business_contexts
    )
    
    # update context
    context.update(
        metric=response.get('metric'),
        intent=intent,
        query=user_message,
        response=response['message']
    )
    
    return jsonify(response)


@app.route('/api/suggestions', methods=['GET'])
def suggestions():
    # get random question suggestions
    return jsonify({
        'suggestions': response_generator.get_random_suggestions(6)
    })


@app.route('/api/clear', methods=['POST'])
def clear_context():
    # clear the conversation context
    context = get_context()
    context.clear()
    return jsonify({'status': 'ok'})


if __name__ == '__main__':
    app.run(debug=True, port=5000)
