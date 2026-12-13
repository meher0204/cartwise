const statusText = document.getElementById("status");
const statusDot = document.querySelector(".status-dot");
const scanButton = document.getElementById("scanButton");
const result = document.getElementById("result");

function detectPlatform(url = "") {
    if (/blinkit\.com/i.test(url)) return "blinkit";
    if (/zepto\.com|zeptonow\.com/i.test(url)) return "zepto";
    return "unknown";
}

function setStatus(platform) {
    const labels = {
        blinkit: "Blinkit detected",
        zepto: "Zepto detected — reader not verified yet",
        unknown: "Open Blinkit or Zepto to get started"
    };
    statusText.textContent = labels[platform];
    statusDot.style.background = platform === "unknown" ? "#f59e0b" : "#16a34a";
    scanButton.textContent = platform === "blinkit"
        ? "Scan my Blinkit cart"
        : platform === "zepto"
            ? "Check Zepto cart"
            : "Open a shopping site";
    scanButton.disabled = platform === "unknown";
}

function parseMoney(value) {
    const cleaned = String(value ?? "").replace(/,/g, "").match(/\d+(?:\.\d{1,2})?/);
    return cleaned ? Number(cleaned[0]) : null;
}

function renderMessage(message) {
    result.replaceChildren();
    const paragraph = document.createElement("p");
    paragraph.textContent = message;
    result.appendChild(paragraph);
}

function renderBlinkitCart(products) {
    result.replaceChildren();

    if (!products.length) {
        renderMessage("No cart products were found. Make sure the cart panel is open, then try again.");
        return;
    }

    const heading = document.createElement("h3");
    heading.textContent = `Found ${products.length} cart item${products.length === 1 ? "" : "s"}`;
    result.appendChild(heading);

    let total = 0;
    let pricedItems = 0;

    for (const product of products) {
        const price = parseMoney(product.price);
        const quantity = Number.isFinite(product.quantity) && product.quantity > 0
            ? product.quantity
            : 1;
        const line = document.createElement("p");

        if (price === null) {
            line.textContent = `${product.name} (${product.size}) — price unavailable`;
        } else {
            const subtotal = price * quantity;
            total += subtotal;
            pricedItems += 1;
            line.textContent = `${product.name} (${product.size}) — ₹${price.toFixed(2)} × ${quantity} = ₹${subtotal.toFixed(2)}`;
        }
        result.appendChild(line);
    }

    const totalElement = document.createElement("h3");
    totalElement.textContent = pricedItems
        ? `Blinkit item total: ₹${total.toFixed(2)}`
        : "Could not read any item prices.";
    result.appendChild(totalElement);

    const note = document.createElement("p");
    note.className = "notice";
    note.textContent = "This is the total of detected item prices only; delivery, handling and platform fees are not included. Cross-platform live prices are not connected yet.";
    result.appendChild(note);
}

async function getActiveTab() {
    const tabs = await chrome.tabs.query({ active: true, currentWindow: true });
    return tabs[0];
}

async function refreshPlatform() {
    const tab = await getActiveTab();
    const platform = detectPlatform(tab?.url);
    setStatus(platform);
    return { tab, platform };
}

refreshPlatform().catch(() => renderMessage("Could not inspect the current tab."));

scanButton.addEventListener("click", async () => {
    scanButton.disabled = true;
    renderMessage("Checking the current cart…");

    try {
        const { tab, platform } = await refreshPlatform();

        if (!tab?.id || platform === "unknown") {
            renderMessage("Open Blinkit or Zepto in this tab first.");
            return;
        }

        if (platform === "zepto") {
            renderMessage("Zepto is detected, but its cart reader has not been implemented or verified. I won't show guessed products or prices. Keep the cart open; Zepto support needs a site-specific test.");
            return;
        }

        const response = await chrome.scripting.executeScript({
            target: { tabId: tab.id },
            func: () => {
                const cards = document.querySelectorAll(
                    'div[class*="DefaultProductCard__Container"]'
                );

                return Array.from(cards).map(card => {
                    const read = selectors => {
                        for (const selector of selectors) {
                            const element = card.querySelector(selector);
                            if (element?.innerText?.trim()) return element.innerText.trim();
                        }
                        return "";
                    };

                    const quantityBox = card.querySelector(
                        '[class*="AddToCart__UpdatedButtonContainer"]'
                    );
                    const quantityText = quantityBox
                        ? Array.from(quantityBox.childNodes)
                            .filter(node => node.nodeType === Node.TEXT_NODE)
                            .map(node => node.textContent.trim())
                            .find(text => /^\d+$/.test(text))
                        : null;

                    return {
                        name: read(['[class*="DefaultProductCard__ProductTitle"]']),
                        size: read(['[class*="ProductVariantContainer"]']),
                        price: read(['[class*="DefaultProductCard__Price"]']),
                        quantity: Number(quantityText || "1")
                    };
                }).filter(product => product.name);
            }
        });

        renderBlinkitCart(response?.[0]?.result || []);
    } catch (error) {
        renderMessage(`Could not scan the cart: ${error.message}. Check that the shopping page is fully loaded and try again.`);
    } finally {
        scanButton.disabled = false;
        await refreshPlatform().catch(() => {});
    }
});
