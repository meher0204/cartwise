function getPrice(value) {
    if (typeof value === "number") {
        return Number.isFinite(value) && value >= 0 ? value : null;
    }

    const normalized = String(value ?? "").replace(/,/g, "");
    const match = normalized.match(/\d+(?:\.\d{1,2})?/);
    return match ? Number(match[0]) : null;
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
        const quantity = Number(product1.quantity) > 0
            ? Number(product1.quantity)
            : 1;

        if (price1 !== null) currentTotal += price1 * quantity;

        const matchIndex = basket2.findIndex((product2, index) =>
            !matchedIndexes.has(index) && productsMatch(product1, product2)
        );

        if (matchIndex === -1) {
            results.push({
                name: product1.name,
                quantity,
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

        if (price1 === null || price2 === null) {
            results.push({
                name: product1.name,
                quantity,
                currentPrice: price1,
                otherPrice: price2,
                status: "Price unavailable",
                savings: null
            });
            return;
        }

        const cost1 = price1 * quantity;
        const cost2 = price2 * quantity;
        matchedCurrentTotal += cost1;
        matchedOtherTotal += cost2;

        const status = cost2 < cost1
            ? "Other platform is cheaper"
            : cost1 < cost2
                ? "Current platform is cheaper"
                : "Same price";

        results.push({
            name: product1.name,
            quantity,
            currentPrice: price1,
            otherPrice: price2,
            status,
            savings: cost1 - cost2
        });
    });

    basket2.forEach((product, index) => {
        const price = getPrice(product.price);
        const quantity = Number(product.quantity) > 0
            ? Number(product.quantity)
            : 1;

        if (price !== null) otherTotal += price * quantity;

        if (!matchedIndexes.has(index)) {
            results.push({
                name: product.name,
                quantity,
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
        matchedCurrentTotal,
        matchedOtherTotal,
        potentialSavings: matchedCurrentTotal - matchedOtherTotal
    };
}
