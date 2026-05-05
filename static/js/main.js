function updateCategoryOptions() {
    const typeSelect = document.getElementById("transaction_type");
    const categorySelect = document.getElementById("category_select");
    if (!typeSelect || !categorySelect || !window.expenseCategories || !window.incomeCategories) return;

    const current = categorySelect.dataset.current || categorySelect.value;
    const categories = typeSelect.value === "income" ? window.incomeCategories : window.expenseCategories;

    categorySelect.innerHTML = "";
    categories.forEach((category) => {
        const option = document.createElement("option");
        option.value = category;
        option.textContent = category;
        if (category === current) option.selected = true;
        categorySelect.appendChild(option);
    });
}

document.addEventListener("DOMContentLoaded", () => {
    const typeSelect = document.getElementById("transaction_type");
    if (typeSelect) {
        updateCategoryOptions();
        typeSelect.addEventListener("change", updateCategoryOptions);
    }
});
