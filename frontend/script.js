
const compareBtn = document.getElementById("compareBtn");
const itemsInput = document.getElementById("items");
const pincodeInput = document.getElementById("pincode");
const statusText = document.getElementById("status");
const resultsSection = document.getElementById("results");
const winnerContainer = document.getElementById("winner");
const storeResults = document.getElementById("storeResults");

compareBtn.addEventListener("click", comparePrices);

async function comparePrices() {
  const items = itemsInput.value.trim();
  const pincode = pincodeInput.value.trim();

  if (!items) {
    statusText.textContent = "Please enter your shopping list.";
    return;
  }

  if (!/^\d{6}$/.test(pincode)) {
    statusText.textContent = "Please enter a valid 6-digit pincode.";
    return;
  }

  compareBtn.disabled = true;
  compareBtn.textContent = "Comparing...";
  statusText.textContent = "Checking sample prices...";
  resultsSection.hidden = true;

  try {
    const response = await fetch("/compare", {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify({
        items: items.replace(/\n+/g, ", "),
        pincode: pincode
      })
    });

    if (!response.ok) {
      throw new Error(`API returned status ${response.status}`);
    }

    const data = await response.json();
    displayResults(data);

    statusText.textContent = "Comparison complete!";
    resultsSection.hidden = false;
  } catch (error) {
    statusText.textContent =
      "Could not connect to the API. Check that your server is running and the endpoint is correct.";
    console.error(error);
  } finally {
    compareBtn.disabled = false;
    compareBtn.innerHTML = 'Compare prices <span>→</span>';
  }
}

function displayResults(data) {
  winnerContainer.replaceChildren();
  storeResults.replaceChildren();

  if (data.cheapest_complete_app) {
    const winner = document.createElement("div");
    winner.className = "winner-card";

    const heading = document.createElement("p");
    heading.className = "eyebrow";
    heading.textContent = "CHEAPEST COMPLETE BASKET";

    const name = document.createElement("h3");
    name.textContent = data.cheapest_complete_app;

    const price = document.createElement("div");
    price.className = "winner-price";
    price.textContent = `₹${data.cheapest_complete_total}`;

    winner.append(heading, name, price);
    winnerContainer.appendChild(winner);
  } else {
    const message = document.createElement("p");
    message.textContent =
      "No store has every product in your shopping list.";
    winnerContainer.appendChild(message);
  }

  data.carts.forEach(cart => {
    const card = document.createElement("article");
    card.className = "store-card";

    const name = document.createElement("h3");
    name.textContent = cart.app;

    const total = document.createElement("div");
    total.className = "store-total";
    total.textContent = cart.complete
      ? `₹${cart.total}`
      : "Incomplete basket";

    const details = document.createElement("p");
    details.textContent =
      `Items: ₹${cart.subtotal} · Fees: ₹${cart.fees}`;

    card.append(name, total, details);

    if (cart.items.length > 0) {
      const list = document.createElement("ul");

      cart.items.forEach(item => {
        const row = document.createElement("li");
        row.textContent =
          `${item.product} × ${item.quantity} — ₹${item.line_total}`;
        list.appendChild(row);
      });

      card.appendChild(list);
    }

    if (cart.missing.length > 0) {
      const missing = document.createElement("p");
      missing.className = "missing";
      missing.textContent = `Missing: ${cart.missing.join(", ")}`;
      card.appendChild(missing);
    }

    storeResults.appendChild(card);
  });
}
