function addChatMessage(chatBox, text, className) {
  const message = document.createElement("p");
  message.className = className;
  message.textContent = text;
  chatBox.appendChild(message);
  chatBox.scrollTop = chatBox.scrollHeight;
  return message;
}

const chatForm = document.getElementById("chat-form");
if (chatForm) {
  chatForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    const input = document.getElementById("chat-input");
    const button = chatForm.querySelector("button[type='submit']");
    const chatBox = document.getElementById("chat-box");
    const message = input.value.trim();
    if (!message) return;

    addChatMessage(chatBox, message, "user-message");
    input.value = "";
    button.disabled = true;
    const responseMessage = addChatMessage(chatBox, "LeadFlow AI is thinking…", "bot-message");

    try {
      const response = await fetch("/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message }),
      });
      const data = await response.json();
      responseMessage.textContent = data.response || data.error || "The assistant could not respond.";
      if (!response.ok) responseMessage.classList.add("error-message");
    } catch (error) {
      responseMessage.textContent = "Unable to connect to the assistant. Please try again.";
      responseMessage.classList.add("error-message");
      console.error("Chat request failed:", error);
    } finally {
      button.disabled = false;
      input.focus();
      chatBox.scrollTop = chatBox.scrollHeight;
    }
  });
}

const leadForm = document.getElementById("lead-form");
if (leadForm) {
  leadForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    const formData = new FormData(leadForm);
    const message = document.getElementById("form-message");
    const button = leadForm.querySelector("button[type='submit']");
    const lead = Object.fromEntries(formData.entries());

    message.textContent = "Submitting your enquiry…";
    message.classList.remove("error-message");
    button.disabled = true;
    try {
      const response = await fetch("/submit-lead", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(lead),
      });
      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.error || "We could not submit your enquiry.");
      }
      message.textContent = `${data.message} Priority: ${data.status}.`;
      leadForm.reset();
    } catch (error) {
      message.textContent = error.message || "Something went wrong. Please try again.";
      message.classList.add("error-message");
      console.error("Lead submission failed:", error);
    } finally {
      button.disabled = false;
    }
  });
}
