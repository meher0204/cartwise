
function normalizeName(name) {
    return name
        .toLowerCase()
        .replace(/[^a-z0-9\s]/g, " ")
        .replace(/\s+/g, " ")
        .trim();
}

function normalizeSize(size) {
    return size
        .toLowerCase()
        .replace(/\s/g, "")
        .replace(/litres?/g, "l")
        .replace(/ltr/g, "l")
        .replace(/grams?/g, "g")
        .replace(/kilograms?/g, "kg")
        .replace(/millilitres?/g, "ml")
        .replace(/milliliters?/g, "ml");
}

function productsMatch(product1, product2) {
    const name1 = normalizeName(product1.name);
    const name2 = normalizeName(product2.name);

    const size1 = normalizeSize(product1.size);
    const size2 = normalizeSize(product2.size);

    // Product sizes must match.
    if (size1 !== size2) {
        return false;
    }

    // Exact normalized name match.
    if (name1 === name2) {
        return true;
    }

    // Check whether all words from the shorter name
    // appear in the longer name.
    const words1 = name1.split(" ");
    const words2 = name2.split(" ");

    const shorter = words1.length <= words2.length
        ? words1
        : words2;

    const longer = words1.length <= words2.length
        ? words2
        : words1;

    return shorter.every(word => longer.includes(word));
}

// Example products for testing.
const blinkitProduct = {
    name: "Amul Dark Chocolate Bar",
    size: "35 g"
};

const zeptoProduct = {
    name: "Amul Dark Chocolate Bar",
    size: "35g"
};

console.log(
    "Matching products:",
    productsMatch(blinkitProduct, zeptoProduct)
);
