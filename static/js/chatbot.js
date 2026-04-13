/**
 * AI Chatbot — AJAX messaging with session support
 */
document.addEventListener('DOMContentLoaded', function() {
    const chatForm = document.getElementById('chat-form');
    const chatInput = document.getElementById('chat-input');
    const chatMessages = document.getElementById('chat-messages');
    const sendBtn = document.getElementById('send-btn');

    if (!chatForm) return;

    chatForm.addEventListener('submit', async function(e) {
        e.preventDefault();

        const message = chatInput.value.trim();
        if (!message) return;

        const sessionId = chatForm.querySelector('[name="session_id"]').value;
        const csrfToken = chatForm.querySelector('[name="csrfmiddlewaretoken"]').value;

        // Add user message to UI
        appendMessage(message, 'USER');
        chatInput.value = '';
        sendBtn.disabled = true;

        // Show typing indicator
        const typingId = showTyping();

        try {
            const formData = new FormData();
            formData.append('message', message);
            formData.append('session_id', sessionId);
            formData.append('csrfmiddlewaretoken', csrfToken);

            const response = await fetch('/ai/chatbot/send/', {
                method: 'POST',
                body: formData,
            });

            const data = await response.json();

            // Remove typing indicator
            removeTyping(typingId);

            if (data.error) {
                appendMessage('Error: ' + data.error, 'ASSISTANT');
            } else {
                appendMessage(data.response, 'ASSISTANT');
            }
        } catch (error) {
            removeTyping(typingId);
            appendMessage('Network error. Please try again.', 'ASSISTANT');
        }

        sendBtn.disabled = false;
        chatInput.focus();
    });

    function appendMessage(text, role) {
        const wrapper = document.createElement('div');
        wrapper.className = `d-flex mb-3 ${role === 'USER' ? 'justify-content-end' : ''}`;

        const bubble = document.createElement('div');
        bubble.className = `chat-bubble ${role === 'USER' ? 'chat-user' : 'chat-assistant'}`;
        bubble.innerHTML = text.replace(/\n/g, '<br>');

        wrapper.appendChild(bubble);
        chatMessages.appendChild(wrapper);
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }

    function showTyping() {
        const id = 'typing-' + Date.now();
        const wrapper = document.createElement('div');
        wrapper.className = 'd-flex mb-3';
        wrapper.id = id;

        wrapper.innerHTML = `
            <div class="chat-bubble chat-assistant">
                <div class="d-flex align-items-center gap-1">
                    <div class="spinner-grow spinner-grow-sm text-muted" style="width:8px;height:8px;"></div>
                    <div class="spinner-grow spinner-grow-sm text-muted" style="width:8px;height:8px;animation-delay:0.15s;"></div>
                    <div class="spinner-grow spinner-grow-sm text-muted" style="width:8px;height:8px;animation-delay:0.3s;"></div>
                </div>
            </div>
        `;
        chatMessages.appendChild(wrapper);
        chatMessages.scrollTop = chatMessages.scrollHeight;
        return id;
    }

    function removeTyping(id) {
        const el = document.getElementById(id);
        if (el) el.remove();
    }

    // Auto-scroll to bottom on load
    if (chatMessages) {
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }
});
