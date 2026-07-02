const API_URL = "http://127.0.0.1:8000/chat";

let currentUserId = null;

const startBtn = document.getElementById("startBtn");
const sendBtn = document.getElementById("sendBtn");

const userIdInput = document.getElementById("userId");
const messageInput = document.getElementById("message");

const chatBox = document.getElementById("chatBox");
const userInfo = document.getElementById("userInfo");

// ----------------------------
// Start Chat
// ----------------------------
startBtn.onclick = () => {

    const id = userIdInput.value.trim();

    if (id === "") {
        alert("Please enter a valid User ID.");
        return;
    }

    currentUserId = Number(id);

    userInfo.innerHTML = "";

    chatBox.innerHTML = `
        <div class="bot-message">
            👋 <strong>Welcome!</strong><br><br>

            You are now connected to the AI Customer Support Assistant.

            <br><br>

            Feel free to ask questions regarding:

            <br>• Refund Policy
            <br>• Delivery Timelines
            <br>• Membership Benefits
            <br>• Account Cancellation
            <br>• Premium Support
        </div>
    `;

    messageInput.focus();
};

// ----------------------------
// Send Button
// ----------------------------
sendBtn.onclick = sendMessage;

// ----------------------------
// Enter Key
// ----------------------------
messageInput.addEventListener("keypress", function(event){

    if(event.key === "Enter"){

        sendMessage();

    }

});

// ----------------------------
// Send Message
// ----------------------------
async function sendMessage(){

    if(currentUserId === null){

        alert("Please click 'Start Chat' first.");

        return;

    }

    const question = messageInput.value.trim();

    if(question === "")
        return;

    // Show User Message

    chatBox.innerHTML += `
        <div class="user-message">

            ${question}

        </div>
    `;

    messageInput.value = "";

    chatBox.scrollTop = chatBox.scrollHeight;

    // Disable button

    sendBtn.disabled = true;

    // Loading

    chatBox.innerHTML += `
        <div class="bot-message" id="loading">

            🤖 Thinking...

        </div>
    `;

    chatBox.scrollTop = chatBox.scrollHeight;

    try{

        const response = await fetch(API_URL,{

            method:"POST",

            headers:{
                "Content-Type":"application/json"
            },

            body:JSON.stringify({

                user_id: currentUserId,

                user_query: question

            })

        });

        const data = await response.json();

        document.getElementById("loading").remove();

        sendBtn.disabled = false;

        // Invalid User

        if(data.detail){

            chatBox.innerHTML += `
                <div class="bot-message">

                    ❌ ${data.detail}

                </div>
            `;

        }

        else{

            // Show User Information

            userInfo.innerHTML = `
                👤 <strong>${data.user.name}</strong>

                &nbsp;&nbsp;&nbsp;

                ⭐ <strong>${data.user.membership_tier} Member</strong>
            `;

            // Bot Response

            chatBox.innerHTML += `
                <div class="bot-message">

                    ${data.answer}

                </div>
            `;

        }

        chatBox.scrollTop = chatBox.scrollHeight;

    }

    catch(error){

        sendBtn.disabled = false;

        if(document.getElementById("loading")){

            document.getElementById("loading").remove();

        }

        chatBox.innerHTML += `
            <div class="bot-message">

                ❌ Unable to connect to the backend server.

            </div>
        `;

        chatBox.scrollTop = chatBox.scrollHeight;

    }

}