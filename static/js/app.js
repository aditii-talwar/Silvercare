// Silvercare Client-side Script

document.addEventListener('DOMContentLoaded', () => {
    // 1. Bhashini Multilingual Chatbot Widget Setup
    const toggler = document.getElementById('chatbotToggler');
    const chatWindow = document.getElementById('chatWindow');
    const closeBtn = document.getElementById('closeChatBtn');
    const chatForm = document.getElementById('chatForm');
    const chatInput = document.getElementById('chatInput');
    const chatBody = document.getElementById('chatBody');
    const langSelect = document.getElementById('chatLanguageSelect');

    if (toggler && chatWindow) {
        toggler.addEventListener('click', () => {
            chatWindow.style.display = chatWindow.style.display === 'flex' ? 'none' : 'flex';
            if (chatWindow.style.display === 'flex' && chatInput) {
                chatInput.focus();
            }
        });

        if (closeBtn) {
            closeBtn.addEventListener('click', () => {
                chatWindow.style.display = 'none';
            });
        }

        // When user switches language in Bhashini selector
        if (langSelect) {
            langSelect.addEventListener('change', async () => {
                const selectedLang = langSelect.value;
                const typingBubble = appendMessage('bot', 'Switching language with Bhashini AI...');

                try {
                    const res = await fetch('/api/chat', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ message: '', language: selectedLang })
                    });
                    const data = await res.json();
                    typingBubble.remove();
                    appendMessage('bot', `<i class="bi bi-translate me-1"></i> <strong>[${data.language_name}]</strong><br>${data.reply}`, true);
                } catch (err) {
                    typingBubble.remove();
                }
            });
        }

        async function sendChatMessage(msg) {
            if (!msg) return;
            const selectedLang = langSelect ? langSelect.value : 'en';

            appendMessage('user', msg);
            const typingBubble = appendMessage('bot', 'SilverBot is typing with Bhashini AI...');

            try {
                const res = await fetch('/api/chat', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ message: msg, language: selectedLang })
                });
                const data = await res.json();
                typingBubble.remove();

                let replyContent = data.reply || "I'm here to help!";
                if (data.action_url) {
                    replyContent += `<br><a href="${data.action_url}" class="btn btn-sm btn-primary-custom mt-2">${data.action_label || 'Proceed'}</a>`;
                }
                appendMessage('bot', replyContent, true);
            } catch (err) {
                typingBubble.remove();
                appendMessage('bot', "Sorry, I am temporarily having trouble connecting to Bhashini AI. Please try again.");
            }
        }

        if (chatForm) {
            chatForm.addEventListener('submit', async (e) => {
                e.preventDefault();
                const msg = chatInput.value.trim();
                if (!msg) return;
                chatInput.value = '';
                await sendChatMessage(msg);
            });
        }

        // Quick-tap topic chips for seniors & fast demos
        document.querySelectorAll('.chat-chip').forEach(chip => {
            chip.addEventListener('click', () => {
                const msg = chip.dataset.msg || chip.textContent.trim();
                sendChatMessage(msg);
            });
        });
    }

    function appendMessage(sender, text, isHTML = false) {
        const bubble = document.createElement('div');
        bubble.className = `chat-bubble ${sender}`;
        if (isHTML) {
            bubble.innerHTML = text;
        } else {
            bubble.textContent = text;
        }
        chatBody.appendChild(bubble);
        chatBody.scrollTop = chatBody.scrollHeight;
        return bubble;
    }

    // 2. Preset Destination Clickers are handled dynamically with nearby places in book.html

    // 3. Real-Time Tracking Poller
    const trackingContainer = document.getElementById('trackingContainer');
    if (trackingContainer) {
        const bookingCode = trackingContainer.dataset.code;
        if (bookingCode) {
            setInterval(async () => {
                try {
                    const response = await fetch(`/api/booking-status/${bookingCode}`);
                    if (response.ok) {
                        const data = await response.json();
                        const currentStatusElem = document.getElementById('currentStatusBadge');
                        if (currentStatusElem && currentStatusElem.textContent.trim() !== data.status) {
                            // Status changed! Reload page to update full timeline and actions
                            window.location.reload();
                        }
                    }
                } catch (e) {
                    console.log('Status polling...', e);
                }
            }, 6000);
        }
    }
});
