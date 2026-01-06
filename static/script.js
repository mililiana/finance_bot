/**
 * Financial Metrics Chatbot - Frontend Logic
 */

// DOM Elements
const messagesContainer = document.getElementById('messages');
const userInput = document.getElementById('userInput');
const suggestionsContainer = document.getElementById('suggestions');

// Configure marked for safe rendering
marked.setOptions({
    breaks: true,
    gfm: true,
    headerIds: false,
    mangle: false
});

/**
 * Send a message to the chatbot
 */
async function sendMessage(event) {
    if (event) event.preventDefault();

    const message = userInput.value.trim();
    if (!message) return;

    // Clear input
    userInput.value = '';

    // Add user message to chat
    addMessage(message, 'user');

    // Show typing indicator
    const typingId = showTypingIndicator();

    try {
        const response = await fetch('/api/chat', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ message })
        });

        const data = await response.json();

        // Remove typing indicator
        removeTypingIndicator(typingId);

        // Add bot response
        addMessage(data.message, 'bot');

        // Update suggestions
        if (data.suggestions) {
            updateSuggestions(data.suggestions);
        }
    } catch (error) {
        console.error('Chat error:', error);
        removeTypingIndicator(typingId);
        addMessage('Sorry, something went wrong. Please try again.', 'bot');
    }
}

/**
 * Add a message to the chat
 */
function addMessage(content, type) {
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${type}-message`;

    const avatar = document.createElement('div');
    avatar.className = 'message-avatar';
    avatar.textContent = type === 'user' ? '👤' : '🤖';

    const contentDiv = document.createElement('div');
    contentDiv.className = 'message-content';

    const bubble = document.createElement('div');
    bubble.className = 'message-bubble';

    if (type === 'bot') {
        // Parse markdown for bot messages
        bubble.innerHTML = marked.parse(content);
    } else {
        bubble.textContent = content;
    }

    contentDiv.appendChild(bubble);
    messageDiv.appendChild(avatar);
    messageDiv.appendChild(contentDiv);

    messagesContainer.appendChild(messageDiv);
    scrollToBottom();
}

/**
 * Show typing indicator
 */
function showTypingIndicator() {
    const id = 'typing-' + Date.now();

    const messageDiv = document.createElement('div');
    messageDiv.className = 'message bot-message';
    messageDiv.id = id;

    const avatar = document.createElement('div');
    avatar.className = 'message-avatar';
    avatar.textContent = '🤖';

    const contentDiv = document.createElement('div');
    contentDiv.className = 'message-content';

    const bubble = document.createElement('div');
    bubble.className = 'message-bubble';
    bubble.innerHTML = `
        <div class="typing-indicator">
            <span></span>
            <span></span>
            <span></span>
        </div>
    `;

    contentDiv.appendChild(bubble);
    messageDiv.appendChild(avatar);
    messageDiv.appendChild(contentDiv);

    messagesContainer.appendChild(messageDiv);
    scrollToBottom();

    return id;
}

/**
 * Remove typing indicator
 */
function removeTypingIndicator(id) {
    const indicator = document.getElementById(id);
    if (indicator) {
        indicator.remove();
    }
}

/**
 * Update suggestion chips
 */
function updateSuggestions(suggestions) {
    suggestionsContainer.innerHTML = '';

    suggestions.forEach(suggestion => {
        const chip = document.createElement('div');
        chip.className = 'suggestion-chip';
        chip.textContent = suggestion;
        chip.onclick = () => sendSuggestion(chip);
        suggestionsContainer.appendChild(chip);
    });
}

/**
 * Send a suggestion as a message
 */
function sendSuggestion(element) {
    userInput.value = element.textContent;
    sendMessage();
}

/**
 * Clear chat and start fresh
 */
async function clearChat() {
    // Clear UI
    messagesContainer.innerHTML = '';

    // Add welcome message back
    const welcomeHtml = `
        <div class="message bot-message">
            <div class="message-avatar">🤖</div>
            <div class="message-content">
                <div class="message-bubble">
                    <p>Hi! I'm <strong>FinBot</strong>, your friendly financial metrics guide. 📊</p>
                    <p>Ask me anything about business metrics like MRR, CAC, LTV, runway, and more!</p>
                </div>
            </div>
        </div>
    `;
    messagesContainer.innerHTML = welcomeHtml;

    // Clear context on server
    try {
        await fetch('/api/clear', { method: 'POST' });
    } catch (error) {
        console.error('Error clearing context:', error);
    }

    // Reset suggestions
    try {
        const response = await fetch('/api/suggestions');
        const data = await response.json();
        updateSuggestions(data.suggestions.slice(0, 4));
    } catch (error) {
        console.error('Error fetching suggestions:', error);
    }
}

/**
 * Scroll chat to bottom
 */
function scrollToBottom() {
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
}

/**
 * Handle Enter key press
 */
userInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
        sendMessage(e);
    }
});

// Focus input on load
userInput.focus();
