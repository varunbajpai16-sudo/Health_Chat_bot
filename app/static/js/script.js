// Debug function to check if script is loaded
console.log("Chatbot script loaded successfully");

async function sendQuestion(event) {
  event.preventDefault(); // Prevent form from submitting traditionally
  
  const q = document.getElementById('question').value;
  console.log("Question submitted:", q);
  
  if (!q) return false;
  
  const chatWindow = document.getElementById('chat-window');
  
  // Add user message to chat
  const userMsg = document.createElement('div');
  userMsg.className = 'message user-message';
  
  const userBubble = document.createElement('div');
  userBubble.className = 'bubble';
  userBubble.textContent = q;
  userMsg.appendChild(userBubble);
  
  chatWindow.appendChild(userMsg);
  
  try {
    console.log("Sending request to /chat/ask");
    const res = await fetch('/chat/ask', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({question: q})
    });
    
    console.log("Response received:", res);
    const data = await res.json();
    console.log("Response data:", data);
    
    // Add bot response to chat
    const botMsg = document.createElement('div');
    botMsg.className = 'message bot-message';
    
    if (data.answer && typeof data.answer === 'object') {
      let formattedResponse = "";
      let extraClass = "";
      let icon = "💬"; // default

      switch (data.answer.type) {
        case "disease_info":
          icon = "🩺";
          formattedResponse += `Information about ${data.answer.name || 'this condition'}:\n\n`;
          formattedResponse += `**Symptoms:** ${data.answer.symptoms}\n`;
          formattedResponse += `**Prevention:** ${data.answer.prevention}\n`;
          formattedResponse += `**Treatment:** ${data.answer.treatment}`;
          extraClass = "disease-info";
          break;

        case "not_found":
          icon = "❓";
          formattedResponse += data.answer.message || "Sorry, no information found.";
          extraClass = "not-found";
          break;

        case "general":
          icon = "💬";
          formattedResponse += data.answer.message || "I'm not sure how to respond.";
          extraClass = "general";
          break;

        case "error":
          icon = "⚠️";
          formattedResponse += data.answer.message || "Something went wrong.";
          extraClass = "error";
          break;

        default:
          formattedResponse += JSON.stringify(data.answer);
          extraClass = "general";
          break;
      }

      botMsg.className = `message bot-message ${extraClass}`;

      // Clear & build icon + bubble structure
      botMsg.innerHTML = "";

      const iconDiv = document.createElement("div");
      iconDiv.className = "icon";
      iconDiv.textContent = icon;

      const bubbleDiv = document.createElement("div");
      bubbleDiv.className = "bubble";
      bubbleDiv.innerText = formattedResponse; // preserves line breaks

      botMsg.appendChild(iconDiv);
      botMsg.appendChild(bubbleDiv);
    } else {
      botMsg.className = "message bot-message general";
      botMsg.innerHTML = `
        <div class="icon">💬</div>
        <div class="bubble">${data.answer || 'No answer available'}</div>
      `;
    }

    chatWindow.appendChild(botMsg);
    
  } catch (error) {
    console.error("Error:", error);
    const errorMsg = document.createElement('div');
    errorMsg.className = 'message bot-message error';
    errorMsg.innerHTML = `
      <div class="icon">⚠️</div>
      <div class="bubble">Sorry, there was an error processing your request.</div>
    `;
    chatWindow.appendChild(errorMsg);
  }
  
  document.getElementById('question').value = '';
  chatWindow.scrollTop = chatWindow.scrollHeight; // Auto-scroll to bottom
  return false;
}

// Add event listener for form submission
document.addEventListener('DOMContentLoaded', function() {
  console.log("DOM fully loaded");
  const form = document.getElementById('ask-form');
  if (form) {
    console.log("Form found, adding event listener");
    form.addEventListener('submit', sendQuestion);
  } else {
    console.error("Form not found!");
  }
});
