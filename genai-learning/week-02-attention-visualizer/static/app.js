const textInput = document.querySelector("#text-input");
const visualizeButton = document.querySelector("#visualize-button");
const tokenCount = document.querySelector("#token-count");
const errorMessage = document.querySelector("#error-message");
const results = document.querySelector("#results");
const headsContainer = document.querySelector("#heads");
const positionTable = document.querySelector("#position-table");
const headDetails = document.querySelector("#head-details");

function countTokens(text) {
  return text.match(/[\p{L}\p{N}_]+|[^\p{L}\p{N}_\s]/gu)?.length ?? 0;
}

function updateTokenCount() {
  tokenCount.textContent = `${countTokens(textInput.value)} / 16 tokens`;
}

function makeVectorTable(tokens, columns, rows, precision = 3) {
  const table = document.createElement("table");
  table.className = "vector-table";
  const header = document.createElement("thead");
  const headerRow = document.createElement("tr");
  const blank = document.createElement("th");
  blank.textContent = "Token";
  headerRow.append(blank);
  columns.forEach((column) => {
    const cell = document.createElement("th");
    cell.textContent = column;
    headerRow.append(cell);
  });
  header.append(headerRow);
  table.append(header);

  const body = document.createElement("tbody");
  rows.forEach((values, index) => {
    const row = document.createElement("tr");
    const label = document.createElement("th");
    label.scope = "row";
    label.textContent = tokens[index];
    row.append(label);
    values.forEach((value) => {
      const cell = document.createElement("td");
      cell.textContent = Number(value).toFixed(precision);
      row.append(cell);
    });
    body.append(row);
  });
  table.append(body);
  return table;
}

function renderHeatmap(head, tokens) {
  const panel = document.createElement("article");
  panel.className = "panel heatmap-panel";
  const title = document.createElement("h2");
  title.textContent = head.name;
  panel.append(title);
  const description = document.createElement("p");
  description.textContent = "Rows query tokens · columns are attended tokens";
  panel.append(description);

  const scroller = document.createElement("div");
  scroller.className = "table-scroll";
  const table = document.createElement("table");
  table.className = "matrix";
  const header = document.createElement("thead");
  const headerRow = document.createElement("tr");
  const corner = document.createElement("th");
  corner.textContent = "Q ↓ / K →";
  headerRow.append(corner);
  tokens.forEach((token) => {
    const cell = document.createElement("th");
    cell.scope = "col";
    cell.textContent = token;
    headerRow.append(cell);
  });
  header.append(headerRow);
  table.append(header);

  const body = document.createElement("tbody");
  head.attention_weights.forEach((weights, rowIndex) => {
    const row = document.createElement("tr");
    const label = document.createElement("th");
    label.scope = "row";
    label.textContent = tokens[rowIndex];
    row.append(label);
    weights.forEach((weight, columnIndex) => {
      const cell = document.createElement("td");
      const intensity = Math.round(30 + weight * 210);
      cell.style.backgroundColor = `rgb(${intensity}, ${Math.max(0, intensity - 38)}, 255)`;
      cell.style.color = weight > 0.35 ? "#fff" : "#17243b";
      cell.textContent = `${(weight * 100).toFixed(1)}%`;
      cell.title = `${tokens[rowIndex]} attends to ${tokens[columnIndex]}: ${(weight * 100).toFixed(1)}%`;
      row.append(cell);
    });
    body.append(row);
  });
  table.append(body);
  scroller.append(table);
  panel.append(scroller);
  return panel;
}

function renderDetails(data) {
  positionTable.replaceChildren(
    makeVectorTable(
      data.tokens,
      ["d₀", "d₁", "d₂", "d₃"],
      data.position_encodings,
    ),
  );
  headDetails.replaceChildren();

  data.heads.forEach((head) => {
    const details = document.createElement("details");
    details.className = "head-detail";
    const summary = document.createElement("summary");
    summary.textContent = `${head.name}: Q, K, V and context vectors`;
    details.append(summary);
    [
      ["Queries (Q)", head.queries],
      ["Keys (K)", head.keys],
      ["Values (V)", head.values],
      ["Context output", head.contextual_vectors],
    ].forEach(([label, vectors]) => {
      const heading = document.createElement("p");
      heading.textContent = label;
      heading.className = "eyebrow";
      heading.style.marginTop = "14px";
      details.append(heading);
      details.append(
        makeVectorTable(data.tokens, ["d₀", "d₁", "d₂", "d₃"], vectors),
      );
    });
    headDetails.append(details);
  });
}

async function visualize() {
  errorMessage.hidden = true;
  visualizeButton.disabled = true;
  visualizeButton.textContent = "Calculating…";
  try {
    const response = await fetch("/api/attention", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text: textInput.value }),
    });
    const payload = await response.json();
    if (!response.ok) {
      const detail = payload.detail;
      throw new Error(typeof detail === "string" ? detail : "Please check your input.");
    }

    headsContainer.replaceChildren(
      ...payload.heads.map((head) => renderHeatmap(head, payload.tokens)),
    );
    renderDetails(payload);
    results.hidden = false;
  } catch (error) {
    errorMessage.textContent = error.message || "Could not calculate attention.";
    errorMessage.hidden = false;
  } finally {
    visualizeButton.disabled = false;
    visualizeButton.textContent = "Visualize attention";
  }
}

textInput.addEventListener("input", updateTokenCount);
visualizeButton.addEventListener("click", visualize);
updateTokenCount();
visualize();
