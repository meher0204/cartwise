
function getPrice(value) {
    if (typeof value === "number") {
        return value;
    }

    return Number(String(value).replace(/[^\d.]/g, ""));
}

function compareBaskets(basket1, basket2) {
    const results = [];
    const matchedIndexes = new Set();

    let currentTotal = 0;
    let otherTotal = 0;
    let matchedCurrentTotal = 0;
    let matchedOtherTotal = 0;

    basket1.forEach(product1 => {
        const price1 = getPrice(product1.price);
        const quantity = Number(product1.quantity) || 1;

        const cost1 = price1 * quantity;
        currentTotal += cost1;

        const matchIndex = basket2.findIndex((product2, index) => {
            return !matchedIndexes.has(index) &&
                productsMatch(product1, product2);
        });

        if (matchIndex === -1) {
            results.push({
                name: product1.name,
                quantity: quantity,
                currentPrice: price1,
                otherPrice: null,
                status: "Unavailable on other platform",
                savings: null
            });

            return;
        }

        matchedIndexes.add(matchIndex);

        const product2 = basket2[matchIndex];
        const price2 = getPrice(product2.price);

        // Compare the same quantity on both platforms.
        const cost2 = price2 * quantity;

        matchedCurrentTotal += cost1;
        matchedOtherTotal += cost2;

        let status = "Same price";

        if (cost2 < cost1) {
            status = "Other platform is cheaper";
        } else if (cost1 < cost2) {
            status = "Current platform is cheaper";
        }

        results.push({
            name: product1.name,
            quantity: quantity,
            currentPrice: price1,
            otherPrice: price2,
            status: status,
            savings: cost1 - cost2
        });
    });

    basket2.forEach((product, index) => {
        const price = getPrice(product.price);
        const quantity = Number(product.quantity) || 1;

        otherTotal += price * quantity;

        if (!matchedIndexes.has(index)) {
            results.push({
                name: product.name,
                quantity: quantity,
                currentPrice: null,
                otherPrice: price,
                status: "Not found in current basket",
                savings: null
            });
        }
    });

    return {
        products: results,
        currentBasketTotal: currentTotal,
        otherBasketTotal: otherTotal,
        matchedCurrentTotal: matchedCurrentTotal,
        matchedOtherTotal: matchedOtherTotal,
        potentialSavings: matchedCurrentTotal - matchedOtherTotal
    };
}
