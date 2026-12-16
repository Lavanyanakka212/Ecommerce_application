document.addEventListener("DOMContentLoaded", () => {
    const button = document.getElementById("razorpay-pay");
    if (!button) return;

    const message = document.getElementById("payment-message");

    button.addEventListener("click", async () => {
        button.disabled = true;
        message.textContent = "Starting payment...";

        try {
            const startResponse = await fetch(button.dataset.startUrl, {
                method: "POST",
                headers: {
                    "X-Checkout-Token": button.dataset.token,
                },
            });
            const start = await startResponse.json();
            if (!startResponse.ok) throw new Error(start.error || "Payment could not start.");
            if (start.paid) {
                window.location.reload();
                return;
            }

            const checkout = new Razorpay({
                key: start.key,
                amount: start.amount,
                currency: start.currency,
                order_id: start.razorpay_order_id,
                handler: async (response) => {
                    const verifyResponse = await fetch(button.dataset.verifyUrl, {
                        method: "POST",
                        headers: {
                            "Content-Type": "application/json",
                            "X-Checkout-Token": button.dataset.token,
                        },
                        body: JSON.stringify(response),
                    });
                    const verified = await verifyResponse.json();
                    if (!verifyResponse.ok) throw new Error(
                        verified.error || "Payment verification failed."
                    );
                    window.location.reload();
                },
            });
            checkout.open();
            button.disabled = false;
            message.textContent = "";
        } catch (error) {
            button.disabled = false;
            message.textContent = error.message;
        }
    });
});
