"use strict";

// =========================================================
// REP-00 Front-end Controller
// =========================================================

const byId = (id) => document.getElementById(id);

const form = byId("recommendation-form");
const button = byId("generate-button");
const status = byId("request-status");


// =========================================================
// 1. HTTP communication
// =========================================================

async function fetchJSON(url, options = {}) {

    const response = await fetch(url, options);

    const data = await response.json();

    if (!response.ok) {
        throw new Error(`Request failed: HTTP ${response.status}`);
    }

    return data;
}


// =========================================================
// 2. Application initialization
// =========================================================

async function initialize() {

    try {
        const health = await fetchJSON("/health");
        const model = await fetchJSON("/api/model");

        byId("service-status").textContent =
            health.status === "healthy"
                ? "Service Online"
                : "Service Unavailable";

        byId("service-status").className =
            health.status === "healthy"
                ? "badge healthy"
                : "badge error";

        byId("known-customers").textContent =
            model.known_customers.toLocaleString();

        byId("catalog-size").textContent =
            model.catalog_size.toLocaleString();

        byId("candidate-id").textContent =
            model.candidate_id;

    } catch (error) {

        byId("service-status").textContent =
            "Service Unavailable";

        byId("service-status").className =
            "badge error";
    }
}


// =========================================================
// 3. Clear previous results
// =========================================================

function clearResults() {

    for (const id of [
        "returned-count",
        "native-count",
        "fallback-count",
        "completeness"
    ]) {
        byId(id).textContent = "--";
    }

    byId("customer-status").textContent = "";

    byId("recommendation-results").replaceChildren();
}


// =========================================================
// 4. Render recommendation results
// =========================================================

function renderResults(data) {

    byId("returned-count").textContent =
        `${data.returned_count}/${data.requested_k}`;

    byId("native-count").textContent =
        data.native_count;

    byId("fallback-count").textContent =
        data.fallback_count;

    byId("completeness").textContent =
        data.complete ? "Complete" : "Incomplete";

    byId("customer-status").textContent =
        data.known_customer
            ? "Known historical customer"
            : "Customer not found in historical data";

    const tbody = byId("recommendation-results");

    tbody.replaceChildren();

    if (data.recommendations.length === 0) {

        const row = tbody.insertRow();
        const cell = row.insertCell();

        cell.colSpan = 3;

        cell.textContent =
            "No recommendations available for this configuration.";

        return;
    }

    for (const item of data.recommendations) {

        const row = tbody.insertRow();

        row.insertCell().textContent = item.rank;

        row.insertCell().textContent = item.stock_code;

        const source = row.insertCell();

        source.textContent = item.source;

        source.className =
            item.source === "native"
                ? "native"
                : "fallback";
    }
}


// =========================================================
// 5. Recommendation request
// =========================================================

form.addEventListener("submit", async (event) => {

    event.preventDefault();

    button.disabled = true;

    clearResults();

    status.textContent = "Generating recommendations...";
    status.className = "";

    const payload = {
        customer_id: Number(byId("customer-id").value),
        k: Number(byId("recommendation-k").value),
        task: byId("task").value,
        use_fallback: byId("use-fallback").checked
    };

    try {

        const data = await fetchJSON("/api/recommend", {
            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify(payload)
        });

        renderResults(data);

        status.textContent = "Recommendation request completed.";

        status.className = "healthy";

    } catch (error) {

        status.textContent = error.message;

        status.className = "error";

    } finally {

        button.disabled = false;
    }
});


// =========================================================
// 6. Initialize application
// =========================================================

initialize();