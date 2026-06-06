function sendMessage() {

    let messageInput = document.getElementById("message");
    let message = messageInput.value.trim();

    if (message === "") {
        return;
    }

    let messages = document.getElementById("messages");

    messages.innerHTML += `
        <div class="user">
            <span>${message}</span>
        </div>
    `;

    messages.innerHTML += `
        <div class="bot" id="typing">
            <span class="typing">
                Typing...
            </span>
        </div>
    `;

    messages.scrollTop = messages.scrollHeight;

    fetch("/api/chat", {
        method: "POST",
        headers: {
            "Content-Type":
            "application/x-www-form-urlencoded"
        },
        body:
        "message=" +
        encodeURIComponent(message)
    })

    .then(response => response.json())

    .then(data => {

        let typingElement =
        document.getElementById("typing");

        if (typingElement) {
            typingElement.remove();
        }

        let answer = data.answer || data.error || "I'm sorry, I couldn't generate a response right now.";

        messages.innerHTML += `
            <div class="bot">
                <span>${answer}</span>
            </div>
        `;

        messageInput.value = "";

        messages.scrollTop =
        messages.scrollHeight;
    })

    .catch(error => {

        let typingElement =
        document.getElementById("typing");

        if (typingElement) {
            typingElement.remove();
        }

        messages.innerHTML += `
            <div class="bot">
                <span>
                    Server Error
                </span>
            </div>
        `;

        console.error(error);
    });
}

/* Enter Key */

document.addEventListener(
    "DOMContentLoaded",
    function () {

        const input =
        document.getElementById("message");

        if (input) {

            input.addEventListener(
                "keypress",
                function (event) {

                    if (
                        event.key === "Enter"
                    ) {

                        event.preventDefault();

                        sendMessage();
                    }
                }
            );
        }

        let messages =
        document.getElementById("messages");

        if (messages) {

            messages.scrollTop =
            messages.scrollHeight;
        }
    }
);

/* Dark Mode */

function toggleDarkMode() {

    document.body.classList.toggle(
        "dark-mode"
    );

    if (
        document.body.classList.contains(
            "dark-mode"
        )
    ) {

        localStorage.setItem(
            "theme",
            "dark"
        );

    } else {

        localStorage.setItem(
            "theme",
            "light"
        );
    }
}

window.onload = function () {

    let theme =
    localStorage.getItem("theme");

    if (theme === "dark") {

        document.body.classList.add(
            "dark-mode"
        );
    }
};

/* Order Tracking */

function trackOrder() {

    let orderId =
    document.getElementById(
        "order_id"
    ).value;

    if(orderId.trim() === ""){

        alert(
            "Please enter Order ID"
        );

        return;
    }

    fetch("/track_order", {

        method: "POST",

        headers: {
            "Content-Type":
            "application/x-www-form-urlencoded"
        },

        body:
        "order_id=" +
        encodeURIComponent(orderId)

    })

    .then(response => response.json())

    .then(data => {

        let result =
        document.getElementById(
            "order_result"
        );

        if(data.status === "Order Not Found"){

            result.innerHTML =
            "❌ Order Not Found";

        }else{

            result.innerHTML =

            "<b>Product:</b> "
            + data.product +

            "<br><b>Status:</b> "
            + data.status;
        }

    })

    .catch(error => {

        console.error(error);

        document.getElementById(
            "order_result"
        ).innerHTML =

        "Server Error";
    });
}

function rate(stars){

    fetch("/feedback",{

        method:"POST",

        headers:{
            "Content-Type":
            "application/x-www-form-urlencoded"
        },

        body:"rating="+stars

    })

    .then(response=>response.text())

    .then(data=>{

        alert("Thank you for your feedback!");

    });

}
