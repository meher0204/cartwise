
const statusText = document.getElementById("status");
const scanButton = document.getElementById("scanButton");
const result = document.getElementById("result");

let currentPlatform = "unknown";

chrome.tabs.query(
    { active: true, currentWindow: true },
    function (tabs) {
        const tab = tabs[0];

        if (!tab.url) return;

        if (tab.url.includes("blinkit.com")) {
            currentPlatform = "blinkit";
            statusText.textContent = "Blinkit detected";
            document.querySelector(".status-dot").style.background = "#16a34a";
        } else if (
            tab.url.includes("zepto.com") ||
            tab.url.includes("zeptonow.com")
        ) {
            currentPlatform = "zepto";
            statusText.textContent = "Zepto detected";
            document.querySelector(".status-dot").style.background = "#16a34a";
        } else {
            statusText.textContent = "Open Blinkit or Zepto to get started";
        }
    }
);

scanButton.addEventListener("click", async function () {
    result.textContent = "Scanning...";

    try {
        const tabs = await chrome.tabs.query({
            active: true,
            currentWindow: true
        });

        const tab = tabs[0];

        if (currentPlatform === "zepto") {
            result.textContent =
                "Zepto detected. Its cart reader is still under development.";
            return;
        }

        if (currentPlatform !== "blinkit") {
            result.textContent = "Please open Blinkit first.";
            return;
        }

        const response = await chrome.scripting.executeScript({
            target: { tabId: tab.id },

            func: () => {
                const cards = document.querySelectorAll(
                    'div[class*="DefaultProductCard__Container"]'
                );

                return Array.from(cards).map(card => {
                    const name = card.querySelector(
                        '[class*="DefaultProductCard__ProductTitle"]'
                    );

                    const size = card.querySelector(
                        '[class*="ProductVariantContainer"]'
                    );

                    const price = card.querySelector(
                        '[class*="DefaultProductCard__Price-sc-"]'
                    );

                    const quantityBox = card.querySelector(
                        '[class*="AddToCart__UpdatedButtonContainer"]'
                    );

                    const quantity = quantityBox
                        ? Array.from(quantityBox.childNodes)
                            .filter(node => node.nodeType === Node.TEXT_NODE)
                            .map(node => node.textContent.trim())
                            .find(text => /^\d+$/.test(text)) || "1"
                        : "1";

                    return {
                        name: name?.innerText.trim() || "Unknown product",
                        size: size?.innerText.trim() || "Not available",
                        price: price?.innerText.trim() || "Not available",
                        quantity: Number(quantity)
                    };
                });
            }
        });

        const products = response[0].result;

        if (products.length === 0) {
            result.textContent = "No cart products found.";
            return;
        }

        let total = 0;

        result.innerHTML = `<h3>Found ${products.length} products:</h3>`;

        products.forEach(product => {
            const priceNumber = Number(
                product.price.replace(/[^\d.]/g, "")
            );

            const subtotal = priceNumber * product.quantity;
            total += subtotal;

            const item = document.createElement("p");

            item.textContent =
                `${product.name} (${product.size}) — ${product.price} × ${product.quantity} = ₹${subtotal.toFixed(2)}`;

            result.appendChild(item);
        });

        const totalElement = document.createElement("h3");
        totalElement.textContent =
            `Blinkit Basket Total: ₹${total.toFixed(2)}`;

        result.appendChild(totalElement);

    } catch (error) {
        result.textContent = "Could not scan cart: " + error.message;
    }
});
