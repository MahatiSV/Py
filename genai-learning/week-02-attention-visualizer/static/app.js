
const textInput = document.querySelector("#text-input");
const visualizeButton = document.querySelector("#visualize-button");
const tokenCount = document.querySelector("#token-count");
const inputHint = document.querySelector("#input-hint");
const errorMessage = document.querySelector("#error-message");
const results = document.querySelector("#results");

const toyResults = document.querySelector("#toy-results");
const realResults = document.querySelector("#real-results");
const realControls = document.querySelector("#real-controls");

const headsContainer = document.querySelector("#heads");
const positionTable = document.querySelector("#position-table");
const headDetails = document.querySelector("#head-details");

const layerSelect = document.querySelector("#layer-select");
const headSelect = document.querySelector("#head-select");

const realTokens = document.querySelector("#real-tokens");
const embeddingDetails = document.querySelector("#embedding-details");
const qkvDetails = document.querySelector("#qkv-details");
const scoreDetails = document.querySelector("#score-details");
const realHeatmap = document.querySelector("#real-heatmap");
const realAttentionDetails = document.querySelector(
  "#real-attention-details"
);
const contextDetails = document.querySelector("#context-details");
const outputDetails = document.querySelector("#output-details");

let activeMode = "toy";
let requestId = 0;

function countTokens(text) {
  return text.match(/[\p{L}\p{N}_]+|[^\p{L}\p{N}_\s]/gu)?.length ?? 0;
}

function getSelectedMode() {
  return document.querySelector('input[name="mode"]:checked').value;
}

function updateMode() {
  activeMode = getSelectedMode();

  const real = activeMode === "real";

  realControls.hidden = !real;
  toyResults.hidden = real;
  realResults.hidden = true;

  inputHint.textContent = real
    ? "DistilBERT supports up to 64 tokens, including special tokens."
    : "Toy mode supports a maximum of 16 tokens.";

  updateTokenCount();
}

function updateTokenCount() {
  const count = countTokens(textInput.value);

  tokenCount.textContent = activeMode === "real"
    ? `${count} approximate tokens`
    : `${count} / 16 tokens`;
}

function createElement(tag, className, text) {
  const element = document.createElement(tag);

  if (className) {
    element.className = className;
  }

  if (text !== undefined) {
    element.textContent = String(text);
  }

  return element;
}

function makeVectorTable(tokens, columns, rows, precision = 3) {
  const table = createElement("table", "vector-table");
  const header = document.createElement("thead");
  const headerRow = document.createElement("tr");

  headerRow.append(createElement("th", "", "Token"));

  columns.forEach((column) => {
    headerRow.append(createElement("th", "", column));
  });

  header.append(headerRow);
  table.append(header);

  const body = document.createElement("tbody");

  rows.forEach((values, index) => {
    const row = document.createElement("tr");
    const label = createElement("th", "", tokens[index] ?? index);

    label.scope = "row";
    row.append(label);

    values.forEach((value) => {
      row.append(
        createElement("td", "", Number(value).toFixed(precision)),
      );
    });

    body.append(row);
  });

  table.append(body);
  return table;
}


function renderHeatmap(head, tokens) {
  const panel = createElement("article", "panel heatmap-panel");

  panel.append(createElement("h2", "", head.name));

  panel.append(
    createElement(
      "p",
      "",
      "Click a query token to inspect its attention distribution.",
    ),
  );

  const detailsContainer = createElement(
    "div",
    "attention-details"
  );

  panel.append(
    renderMatrix(
      head.attention_weights,
      tokens,
      1,
      true,
      detailsContainer
    )
  );

  panel.append(detailsContainer);

  return panel;
}



function renderMatrix(
  matrix,
  tokens,
  precision = 1,
  interactive = false,
  detailsContainer = null
) {
  const scroller = createElement("div", "table-scroll");
  const table = createElement("table", "matrix");

  const header = document.createElement("thead");
  const headerRow = document.createElement("tr");

  headerRow.append(createElement("th", "", "Q ↓ / K →"));

  tokens.forEach((token) => {
    const th = createElement("th", "", token);
    th.scope = "col";
    headerRow.append(th);
  });

  header.append(headerRow);
  table.append(header);

  const body = document.createElement("tbody");

  matrix.forEach((rowValues, rowIndex) => {
    const row = document.createElement("tr");

    const rowHeader = createElement(
      "th",
      interactive ? "attention-row-header" : "",
      tokens[rowIndex] ?? rowIndex
    );

    rowHeader.scope = "row";

    if (interactive) {
      rowHeader.tabIndex = 0;
      rowHeader.setAttribute("role", "button");
      rowHeader.setAttribute("aria-pressed", "false");

      rowHeader.setAttribute(
        "aria-label",
        `Inspect attention from ${tokens[rowIndex]}`
      );

      const selectRow = () => {
        table.querySelectorAll(".attention-row-header").forEach(
          (item) => {
            item.setAttribute("aria-pressed", "false");
          }
        );

        table.querySelectorAll("tbody tr").forEach(
          (item) => {
            item.classList.remove("selected-attention-row");
          }
        );

        row.classList.add("selected-attention-row");

        rowHeader.setAttribute("aria-pressed", "true");

        const weights = rowValues.map((weight, index) => ({
          token: tokens[index],
          weight
        }));

        weights.sort((a, b) => b.weight - a.weight);

        const details = createElement(
          "div",
          "attention-details-content"
        );

        details.append(
          createElement(
            "h3",
            "",
            `Attention from "${tokens[rowIndex]}"`
          )
        );

        weights.forEach((item) => {
          const line = createElement(
            "div",
            "attention-weight"
          );

          const label = createElement(
            "span",
            "",
            item.token
          );

          const percentage = createElement(
            "strong",
            "",
            `${(item.weight * 100).toFixed(2)}%`
          );

          line.append(label, percentage);
          details.append(line);
        });

        if (detailsContainer) {
          detailsContainer.replaceChildren(details);
        }
      };

      rowHeader.addEventListener("click", selectRow);

      rowHeader.addEventListener("keydown", (event) => {
        if (event.key === "Enter" || event.key === " ") {
          event.preventDefault();
          selectRow();
        }
      });
    }

    row.append(rowHeader);

    rowValues.forEach((weight) => {
      const cell = createElement(
        "td",
        "",
        precision === 1
          ? `${(weight * 100).toFixed(1)}%`
          : Number(weight).toFixed(precision)
      );

      if (precision === 1) {
        const intensity = Math.round(30 + weight * 210);

        cell.style.backgroundColor =
          `rgb(${intensity}, ${Math.max(0, intensity - 38)}, 255)`;

        cell.style.color = weight > 0.35 ? "#fff" : "#17243b";
      }

      row.append(cell);
    });

    body.append(row);
  });

  table.append(body);
  scroller.append(table);

  return scroller;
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
    const details = createElement("details", "head-detail");
    const summary = createElement(
      "summary",
      "",
      `${head.name}: Q, K, V and context vectors`,
    );

    details.append(summary);

    [
      ["Queries (Q)", head.queries],
      ["Keys (K)", head.keys],
      ["Values (V)", head.values],
      ["Context output", head.contextual_vectors],
    ].forEach(([label, vectors]) => {
      details.append(createElement("p", "eyebrow", label));

      details.append(
        makeVectorTable(
          data.tokens,
          ["d₀", "d₁", "d₂", "d₃"],
          vectors,
        ),
      );
    });

    headDetails.append(details);
  });
}

async function postJSON(url, payload) {
  const response = await fetch(url, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(payload),
  });

  const data = await response.json();

  if (!response.ok) {
    const detail = data.detail;

    const message = typeof detail === "string"
      ? detail
      : Array.isArray(detail)
        ? detail.map((item) => item.msg).join("; ")
        : "The server could not process this request.";

    throw new Error(message);
  }

  return data;
}

async function visualizeToy(currentRequest) {
  const payload = await postJSON("/api/attention", {
    text: textInput.value,
  });

  // Ignore outdated responses.
  if (currentRequest !== requestId || activeMode !== "toy") {
    return;
  }

  headsContainer.replaceChildren(
    ...payload.heads.map((head) =>
      renderHeatmap(head, payload.tokens),
    ),
  );

  renderDetails(payload);

  document.querySelector("#model-summary").replaceChildren(
    createElement("h2", "", "Toy attention simulation"),
    createElement(
      "p",
      "",
      `${payload.tokens.length} tokens · 4 dimensions · 2 educational heads`,
    ),
  );

  results.hidden = false;
  toyResults.hidden = false;
  realResults.hidden = true;
}

function renderTokenInformation(data) {
  realTokens.replaceChildren();

  data.tokens.forEach((item) => {
    const token = createElement("div", "token-chip");

    token.append(
      createElement("strong", "", item.token),
      createElement("small", "", `Position ${item.position}`),
      createElement("small", "", `ID: ${item.token_id}`),
    );

    if (item.is_special) {
      token.append(createElement("small", "special-label", "Special"));
    }

    realTokens.append(token);
  });
}

function renderEmbeddingStages(data) {
  embeddingDetails.replaceChildren();

  const stages = [
    ["Token embeddings", data.embedding_stages.token_embeddings],
    ["Position embeddings", data.embedding_stages.position_embeddings],
    ["Combined embeddings", data.embedding_stages.combined_embeddings],
    ["Layer-normalized embeddings", data.embedding_stages.normalized_embeddings],
  ];

  stages.forEach(([title, vectors]) => {
    const details = createElement("details", "head-detail");
    details.append(createElement("summary", "", title));

    const rows = vectors.map((item) => item.values_preview);

    const table = makeVectorTable(
      vectors.map((item) => item.token),
      Array.from(
        { length: data.hidden_dimension > 8 ? 8 : data.hidden_dimension },
        (_, index) => `d${index}`,
      ),
      rows,
      4,
    );

    details.append(table);

    const norms = vectors.map((item) => ({
      token: item.token,
      norm: item.l2_norm,
    }));

    const normText = norms
      .map((item) => `${item.token}: ${item.norm}`)
      .join(" · ");

    details.append(createElement("p", "vector-norms", `L2 norms: ${normText}`));

    details.append(
      createElement(
        "p",
        "hint-text",
        "Showing the first 8 dimensions of each 768-dimensional vector.",
      ),
    );

    embeddingDetails.append(details);
  });
}

function renderAttentionVectors(data) {
  qkvDetails.replaceChildren();

  const sections = [
    ["Query vectors (Q)", data.query],
    ["Key vectors (K)", data.key],
    ["Value vectors (V)", data.value],
  ];

  sections.forEach(([title, vectors]) => {
    const details = createElement("details", "head-detail");
    details.append(createElement("summary", "", title));

    details.append(
      makeVectorTable(
        data.tokens,
        Array.from(
          { length: 8 },
          (_, index) => `d${index}`,
        ),
        vectors.map((item) => item.values_preview),
        4,
      ),
    );

    details.append(
      createElement(
        "p",
        "hint-text",
        "First 8 dimensions shown. Each actual head vector has 64 dimensions.",
      ),
    );

    qkvDetails.append(details);
  });
}

function renderAttentionScores(data) {
  scoreDetails.replaceChildren();

  [
    ["Raw attention scores (QKᵀ)", data.raw_scores],
    ["Scaled attention scores (QKᵀ / √64)", data.scaled_scores],
  ].forEach(([title, matrix]) => {
    const details = createElement("details", "head-detail");
    details.append(createElement("summary", "", title));

    details.append(renderMatrix(matrix, data.tokens, 4));
    scoreDetails.append(details);
  });

  const verification = data.verification.max_attention_difference;

  scoreDetails.append(
    createElement(
      "p",
      "verification",
      `Maximum difference from Hugging Face reference attention: ${verification}`,
    ),
  );

realAttentionDetails.replaceChildren();

realHeatmap.replaceChildren(
  createElement("h3", "", "Actual attention weights"),
  createElement(
    "p",
    "",
    "Click a query token to inspect its attention distribution.",
  ),
  renderMatrix(
    data.attention_weights,
    data.tokens,
    1,
    true,
    realAttentionDetails
  )
);
}

function renderContext(data) {
  contextDetails.replaceChildren();

  contextDetails.append(
    makeVectorTable(
      data.tokens,
      Array.from({ length: 8 }, (_, index) => `d${index}`),
      data.head_context.map((item) => item.values_preview),
      4,
    ),
  );

  contextDetails.append(
    createElement(
      "p",
      "hint-text",
      "Context vectors are calculated by multiplying attention weights by V.",
    ),
  );
}

function renderMultiHeadOutput(data) {
  outputDetails.replaceChildren();

  outputDetails.append(
    makeVectorTable(
      data.tokens,
      Array.from({ length: 8 }, (_, index) => `d${index}`),
      data.multi_head_output.map((item) => item.values_preview),
      4,
    ),
  );

  outputDetails.append(
    createElement(
      "p",
      "hint-text",
      "The concatenated output of all 12 heads is passed through DistilBERT's learned output projection. First 8 of 768 dimensions shown.",
    ),
  );
}

async function visualizeReal(currentRequest) {
  const payload = {
    text: textInput.value,
  };

  const layer = Number(layerSelect.value);
  const head = Number(headSelect.value);

  visualizeButton.textContent = "Loading pretrained model data…";

    const [embeddings, attention] = await Promise.all([
    postJSON("/api/embeddings", payload),
    postJSON(
      `/api/real-attention?layer_index=${layer}&head_index=${head}`,
      payload,
    ),
  ]);

  // Ignore outdated responses.
  if (
    currentRequest !== requestId ||
    activeMode !== "real"
  ) {
    return;
  }

  document.querySelector("#model-summary").replaceChildren(
    createElement("h2", "", attention.model_id),
    createElement(
      "p",
      "",
      `${attention.num_layers} layers · ${attention.num_heads} heads · ${attention.hidden_dimension} hidden dimensions · ${attention.head_dimension} dimensions per head`,
    ),
    createElement(
      "p",
      "verification",
      `Selected layer: ${attention.layer_index} · Selected head: ${attention.head_index}`,
    ),
  );

  renderTokenInformation(embeddings);
  renderEmbeddingStages(embeddings);
  renderAttentionVectors(attention);
  renderAttentionScores(attention);
  renderContext(attention);
  renderMultiHeadOutput(attention);

  results.hidden = false;
  toyResults.hidden = true;
  realResults.hidden = false;
}

async function visualize() {
  const currentRequest = ++requestId;
  errorMessage.hidden = true;
  visualizeButton.disabled = true;

  try {
    if (!textInput.value.trim()) {
      throw new Error("Please enter some text.");
    }

    if (activeMode === "toy") {
      await visualizeToy(currentRequest);
    } else {
      await visualizeReal(currentRequest);
    }
  } catch (error) {
    errorMessage.textContent =
      error.message || "Could not calculate attention.";

    errorMessage.hidden = false;
    } finally {
    if (currentRequest === requestId) {
      visualizeButton.disabled = false;
      visualizeButton.textContent = "Visualize attention";
    }
  }
}

function initializeSelectors() {
  for (let index = 0; index < 6; index++) {
    layerSelect.add(
      new Option(`Layer ${index}`, String(index)),
    );
  }

  for (let index = 0; index < 12; index++) {
    headSelect.add(
      new Option(`Head ${index}`, String(index)),
    );
  }
}

document.querySelectorAll('input[name="mode"]').forEach((radio) => {
  radio.addEventListener("change", () => {
    updateMode();
    visualize();
  });
});

textInput.addEventListener("input", updateTokenCount);

layerSelect.addEventListener("change", () => {
  if (activeMode === "real") {
    visualize();
  }
});

headSelect.addEventListener("change", () => {
  if (activeMode === "real") {
    visualize();
  }
});

visualizeButton.addEventListener("click", visualize);

initializeSelectors();
updateMode();
visualize();
