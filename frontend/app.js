const itemInput = document.getElementById("itemInput");
const addBtn = document.getElementById("addBtn");
const shoppingList = document.getElementById("shoppingList");
const itemCount = document.getElementById("itemCount");
const searchBtn = document.getElementById("searchBtn");
const resultsSection = document.getElementById("resultsSection");
const resultsContainer = document.getElementById("resultsContainer");
const loading = document.getElementById("loading");
const demoNotice = document.getElementById("demoNotice");

let items = [];

// Check demo mode on load
fetch("/api/health")
  .then((r) => r.json())
  .then((data) => {
    if (data.demo_mode) demoNotice.classList.remove("hidden");
  })
  .catch(() => {});

function renderList() {
  itemCount.textContent = items.length;
  searchBtn.disabled = items.length === 0;

  if (items.length === 0) {
    shoppingList.innerHTML = '<li class="empty-state">Add items to get started</li>';
    return;
  }

  shoppingList.innerHTML = items
    .map(
      (name, i) => `
    <li>
      <span class="item-name">${escapeHtml(name)}</span>
      <button class="delete-btn" data-index="${i}">&times;</button>
    </li>`
    )
    .join("");
}

function addItem() {
  const name = itemInput.value.trim();
  if (!name) return;
  items.push(name);
  itemInput.value = "";
  itemInput.focus();
  renderList();
}

function removeItem(index) {
  items.splice(index, 1);
  renderList();
}

async function searchAll() {
  if (items.length === 0) return;

  loading.classList.remove("hidden");
  resultsSection.classList.add("hidden");
  searchBtn.disabled = true;

  try {
    const body = { items: items.map((name) => ({ name })) };
    const res = await fetch("/api/search", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });

    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      throw new Error(err.detail || `Server error ${res.status}`);
    }

    const data = await res.json();
    renderResults(data.results);
  } catch (e) {
    resultsContainer.innerHTML = `<div class="demo-notice">Error: ${escapeHtml(e.message)}</div>`;
    resultsSection.classList.remove("hidden");
  } finally {
    loading.classList.add("hidden");
    searchBtn.disabled = false;
  }
}

function renderResults(results) {
  resultsContainer.innerHTML = results.map((item) => `
    <div class="item-result-group">
      <div class="item-result-header">
        <h3>${escapeHtml(item.item)}</h3>
        <div class="item-meta">
          <span class="tag tag-category">${escapeHtml(item.category)}</span>
          <span class="tag tag-intent">${escapeHtml(item.intent)}</span>
          ${item.platforms.map((p) => `<span class="tag tag-platform">${escapeHtml(p)}</span>`).join("")}
        </div>
      </div>
      <div class="product-cards">
        ${item.results.map((r) => `
          <div class="product-card">
            <img src="${escapeHtml(r.image)}" alt="${escapeHtml(r.product_name)}" loading="lazy">
            <div class="product-info">
              <div class="platform-label">${escapeHtml(r.platform)}</div>
              <div class="product-name">${escapeHtml(r.product_name)}</div>
              <div class="price">${escapeHtml(r.price)}</div>
              <div class="delivery">${escapeHtml(r.delivery)}</div>
              <a class="buy-link" href="${escapeHtml(r.link)}" target="_blank" rel="noopener">Buy now &rarr;</a>
            </div>
          </div>
        `).join("")}
      </div>
    </div>
  `).join("");

  resultsSection.classList.remove("hidden");
}

function escapeHtml(str) {
  const div = document.createElement("div");
  div.textContent = str;
  return div.innerHTML;
}

// Event listeners
addBtn.addEventListener("click", addItem);
itemInput.addEventListener("keydown", (e) => {
  if (e.key === "Enter") addItem();
});
shoppingList.addEventListener("click", (e) => {
  if (e.target.classList.contains("delete-btn")) {
    removeItem(parseInt(e.target.dataset.index, 10));
  }
});
searchBtn.addEventListener("click", searchAll);

// Initial render
renderList();
