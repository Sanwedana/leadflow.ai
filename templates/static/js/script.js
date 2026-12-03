// AI Chatbot
async function sendMessage() {
  const input = document.getElementById("chat-input");
  const chatBox = document.getElementById("chat-box");

  const message = input.value.trim();

  if (!message) return;

  chatBox.innerHTML += `<p><strong>You:</strong> ${message}</p>`;
  input.value = "";

  const loading = document.createElement("p");
  loading.textContent = "LeadFlow AI is thinking...";
  chatBox.appendChild(loading);

  try {
    const response = await fetch("/chat", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ message: message }),
    });

    const data = await response.json();
    loading.remove();

    chatBox.innerHTML += `<p><strong>LeadFlow AI:</strong> ${data.response || data.error}</p>`;
  } catch (error) {
    loading.textContent = "Unable to connect to the AI assistant.";
    console.error(error);
  }
}

// Lead Capture Form
document
  .getElementById("lead-form")
  .addEventListener("submit", async function (event) {
    event.preventDefault();

    const formData = new FormData(this);

    const lead = {
      name: formData.get("name"),
      email: formData.get("email"),
      phone: formData.get("phone"),
      query: formData.get("query"),
    };

    try {
      const response = await fetch("/submit-lead", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(lead),
      });

      const data = await response.json();

      document.getElementById("form-message").textContent =
        data.message || data.error;

      if (response.ok) {
        this.reset();
      }
    } catch (error) {
      document.getElementById("form-message").textContent =
        "Unable to submit your details. Please try again.";
      console.error(error);
    }
  });
