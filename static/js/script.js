function addChatMessage(chatBox, text, className) {
  const message = document.createElement("p");
  message.className = className;
  message.textContent = text;
  chatBox.appendChild(message);
  chatBox.scrollTop = chatBox.scrollHeight;
  return message;
}

function appendAssistantContent(element, content) {
  const text = String(content ?? "").replace(/\r\n?/g, "\n");
  const tokenPattern = /(\*\*[^*\n]+?\*\*|\*[^*\n]+?\*|`[^`\n]+`|\n)/g;
  let cursor = 0;

  for (const match of text.matchAll(tokenPattern)) {
    const token = match[0];
    const index = match.index;
    if (index > cursor) {
      element.appendChild(document.createTextNode(text.slice(cursor, index)));
    }

    if (token === "\n") {
      element.appendChild(document.createElement("br"));
    } else {
      const formatted = document.createElement(
        token.startsWith("**") ? "strong" : token.startsWith("*") ? "em" : "code"
      );
      formatted.textContent = token.startsWith("**")
        ? token.slice(2, -2)
        : token.slice(1, -1);
      element.appendChild(formatted);
    }
    cursor = index + token.length;
  }

  if (cursor < text.length) {
    element.appendChild(document.createTextNode(text.slice(cursor)));
  }
}

const chatCard = document.getElementById("chat-card");
const expandChatButton = document.getElementById("chat-expand");
if (chatCard && expandChatButton) {
  expandChatButton.addEventListener("click", () => {
    const expanded = chatCard.classList.toggle("chat-expanded");
    expandChatButton.setAttribute("aria-expanded", String(expanded));
    expandChatButton.textContent = expanded ? "Restore size" : "Enlarge chat";
  });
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
    const responseMessage = addChatMessage(
      chatBox,
      "LeadFlow AI is thinking...",
      "bot-message assistant-response"
    );

    try {
      const response = await fetch("/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message }),
      });
      const contentType = response.headers.get("content-type") || "";
      if (!contentType.includes("application/json")) {
        throw new Error(
          `The server returned HTTP ${response.status} instead of JSON. Check the Render runtime logs.`
        );
      }
      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.error || `The chat request failed (HTTP ${response.status}).`);
      }
      responseMessage.replaceChildren();
      appendAssistantContent(
        responseMessage,
        data.response || data.error || "The assistant could not respond."
      );
      if (!data.response) responseMessage.classList.add("error-message");
    } catch (error) {
      responseMessage.textContent = error instanceof TypeError
        ? "Unable to reach the chat service. Check that the Render deployment is live."
        : error.message || "The assistant could not respond. Please try again.";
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

    message.textContent = "Submitting your enquiry...";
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
