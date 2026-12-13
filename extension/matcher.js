function normalizeName(name) {
    return String(name ?? "")
        .toLowerCase()
        .replace(/[^a-z0-9\s]/g, " ")
        .replace(/\s+/g, " ")
        .trim();
}

function normalizeSize(size) {
    return String(size ?? "")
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
    const name1 = normalizeName(product1?.name);
    const name2 = normalizeName(product2?.name);
    const size1 = normalizeSize(product1?.size);
    const size2 = normalizeSize(product2?.size);

    if (!name1 || !name2 || !size1 || size1 !== size2) return false;
    if (name1 === name2) return true;

    const words1 = name1.split(" ");
    const words2 = name2.split(" ");
    const shorter = words1.length <= words2.length ? words1 : words2;
    const longer = words1.length <= words2.length ? words2 : words1;

    return shorter.every(word => longer.includes(word));
}
