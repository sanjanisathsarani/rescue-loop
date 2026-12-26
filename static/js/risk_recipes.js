document.addEventListener("DOMContentLoaded", loadRiskRecipes);

async function loadRiskRecipes() {
    const container = document.getElementById("rr-items");
    const message = document.getElementById("rr-message");

    if (!container || !message) return;

    container.replaceChildren();
    message.textContent = "Loading food items...";

    try {
        const response = await fetch("/api/risk-recipes");

        if (response.status === 401) {
            message.textContent = "Please log in to view your food items.";
            return;
        }

        if (!response.ok) {
            throw new Error("Unable to load food items");
        }

        const data = await response.json();

        if (data.items.length === 0) {
            message.textContent = "No food items available.";
            return;
        }

        message.textContent = "";

        data.items.forEach(item => {
            container.appendChild(createRiskCard(item));
        });

    } catch (error) {
        message.textContent = "Unable to load food risk information.";
        console.error(error);
    }
}

function createRiskCard(item) {
    const card = document.createElement("article");
    card.className = "rr-card";

    const statusClasses = new Map([
        ["Safe", "rr-safe"],
        ["Use Soon", "rr-use-soon"],
        ["Critical", "rr-critical"],
        ["Expired", "rr-expired"]
    ]);

    const title = document.createElement("h3");
    title.textContent = item.name;

    const badge = document.createElement("span");
    badge.className = "rr-badge " +
        (statusClasses.get(item.risk_status) || "rr-unknown");
    badge.textContent = item.risk_status;

    const details = document.createElement("p");
    details.textContent = `${item.category} | ${item.storage}`;

    const expiry = document.createElement("p");
    expiry.textContent = `Expiry date: ${item.expiry_date}`;

    const days = document.createElement("p");
    days.textContent = item.days_left === null
        ? "Days remaining: Unknown"
        : `Days remaining: ${Math.max(0, item.days_left)}`;

    card.append(title, badge, details, expiry, days);

    if (Number.isFinite(item.remaining_percentage)) {
        const percentage = Math.max(
            0, Math.min(100, item.remaining_percentage)
        );

        const label = document.createElement("p");
        label.textContent = `Remaining shelf life: ${percentage}%`;

        const progress = document.createElement("div");
        progress.className = "rr-progress";

        const fill = document.createElement("div");
        fill.className = "rr-progress-fill " +
            (statusClasses.get(item.risk_status) || "rr-unknown");
        fill.style.width = `${percentage}%`;

        progress.appendChild(fill);
        card.append(label, progress);
    }

    if (item.recipe_suggestion &&
        item.risk_status !== "Expired" &&
        item.risk_status !== "Unknown") {
        const recipe = document.createElement("div");
        recipe.className = "rr-recipe";
        recipe.textContent = `Recipe idea: ${item.recipe_suggestion}`;
        card.appendChild(recipe);
    }

    return card;
}