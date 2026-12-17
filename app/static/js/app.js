
"use strict";

// =========================================================
// REP-00 Front-end Controller
// Steps 8 and 9: Deployment and GenAI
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
        "completeness",
        "genai-latency",
        "genai-input-tokens",
        "genai-output-tokens",
        "genai-total-tokens",
        "genai-neurons"
    ]) {
        byId(id).textContent = "--";
    }

    byId("customer-status").textContent = "";

    byId("recommendation-results").replaceChildren();

    byId("explanation-source").textContent = "Processing...";
    byId("explanation-source").className = "badge";

    byId("explanation-model").textContent = "";
    byId("explanation-status").textContent = "";

    byId("explanation").textContent =
        "Preparing recommendation explanation...";
}


// =========================================================
// 4. Inference telemetry formatting
// =========================================================

function formatMetric(value, decimals = 0) {

    if (typeof value !== "number" || !Number.isFinite(value)) {
        return "--";
    }

    return value.toLocaleString(undefined, {
        minimumFractionDigits: decimals,
        maximumFractionDigits: decimals
    });
}


// =========================================================
// 5. Render recommendation explanation
// =========================================================

function renderExplanation(explanation) {

    if (!explanation) {

        byId("explanation-source").textContent = "Unavailable";

        byId("explanation").textContent =
            "No explanation was returned by the service.";

        return;
    }

    const generated = explanation.source === "genai";

    byId("explanation-source").textContent =
        generated
            ? "GenAI-assisted"
            : "Deterministic";

    byId("explanation-source").className =
        generated ? "badge healthy" : "badge";

    byId("explanation-model").textContent =
        generated
            ? `Cloudflare Workers AI | ${explanation.model}`
            : "Local evidence-based explanation";

    byId("explanation").textContent = explanation.text;

    if (explanation.status === "success") {

        byId("explanation-status").textContent =
            "Hosted inference completed and output validated.";

    } else if (explanation.status === "disabled") {

        byId("explanation-status").textContent =
            "Hosted inference was not enabled for this request.";

    } else {

        byId("explanation-status").textContent =
            `Local explanation used: ${explanation.status}.`;
    }

    byId("genai-latency").textContent =
        formatMetric(explanation.latency_ms, 2);

    byId("genai-input-tokens").textContent =
        formatMetric(explanation.prompt_tokens);

    byId("genai-output-tokens").textContent =
        formatMetric(explanation.completion_tokens);

    byId("genai-total-tokens").textContent =
        formatMetric(explanation.total_tokens);

    byId("genai-neurons").textContent =
        formatMetric(explanation.neurons, 4);
}


// =========================================================
// 6. Render recommendation results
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

    // CA-04: Render explanations before checking for empty results.
    renderExplanation(data.explanation);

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
// 7. Recommendation request
// =========================================================

form.addEventListener("submit", async (event) => {

    event.preventDefault();

    button.disabled = true;

    clearResults();

    const payload = {
        customer_id: Number(byId("customer-id").value),
        k: Number(byId("recommendation-k").value),
        task: byId("task").value,
        use_fallback: byId("use-fallback").checked,
        use_genai: byId("use-genai").checked
    };

    status.textContent =
        payload.use_genai
            ? "Generating recommendations and GenAI explanation..."
            : "Generating recommendations...";

    status.className = "";

    try {

        const data = await fetchJSON("/api/recommend", {
            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify(payload)
        });

        renderResults(data);

        status.textContent =
            "Recommendation request completed.";

        status.className = "healthy";

    } catch (error) {

        status.textContent = error.message;
        status.className = "error";

        byId("explanation-source").textContent = "Unavailable";
        byId("explanation-source").className = "badge error";

        byId("explanation").textContent =
            "The recommendation request could not be completed.";

    } finally {

        button.disabled = false;
    }
});


// =========================================================
// 8. Initialize application
// =========================================================

initialize();
