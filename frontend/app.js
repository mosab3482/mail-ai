// API base — adjust if needed
const API = "http://localhost:8000";

// Current state
let currentEmailId = null;
let allEmails = [];
let chart = null;

// i18n strings
const i18n = {
  en: {
    nav_dashboard: "Dashboard", nav_inbox: "Inbox",
    btn_process: "Process Inbox", status_live: "Live",
    page_dashboard: "Dashboard", page_inbox: "Inbox",
    stat_total: "Total Emails", stat_replied: "Replied",
    stat_pending: "Pending", stat_rate: "Reply Rate",
    chart_title: "Category Breakdown", recent_title: "Recent Emails",
    view_all: "View all →", filter_all_cats: "All Categories",
    filter_all_langs: "All Languages", filter_all_status: "All Status",
    th_sender: "Sender", th_subject: "Subject", th_category: "Category",
    th_lang: "Language", th_status: "Status", th_date: "Date",
    panel_original: "📧 Original Email", panel_reply: "🤖 AI Reply",
    btn_send: "Send Reply", btn_save: "Save Draft",
    empty_inbox: "No emails yet. Process your inbox to get started.",
    lang_label: "العربية",
  },
  ar: {
    nav_dashboard: "لوحة التحكم", nav_inbox: "البريد الوارد",
    btn_process: "معالجة البريد", status_live: "مباشر",
    page_dashboard: "لوحة التحكم", page_inbox: "البريد الوارد",
    stat_total: "إجمالي الرسائل", stat_replied: "تم الرد",
    stat_pending: "قيد الانتظار", stat_rate: "معدل الرد",
    chart_title: "توزيع الفئات", recent_title: "أحدث الرسائل",
    view_all: "عرض الكل ←", filter_all_cats: "كل الفئات",
    filter_all_langs: "كل اللغات", filter_all_status: "كل الحالات",
    th_sender: "المرسل", th_subject: "الموضوع", th_category: "الفئة",
    th_lang: "اللغة", th_status: "الحالة", th_date: "التاريخ",
    panel_original: "📧 البريد الأصلي", panel_reply: "🤖 الرد الذكي",
    btn_send: "إرسال الرد", btn_save: "حفظ كمسودة",
    empty_inbox: "لا توجد رسائل بعد. اضغط معالجة البريد للبدء.",
    lang_label: "English",
  }
};

let currentLang = "en";

// Apply all i18n strings
function applyI18n() {
  document.querySelectorAll("[data-i18n]").forEach(el => {
    const key = el.getAttribute("data-i18n");
    if (i18n[currentLang][key]) el.textContent = i18n[currentLang][key];
  });
  document.getElementById("lang-label").textContent = i18n[currentLang].lang_label;
}

// Toggle EN/AR language + RTL
function toggleLanguage() {
  currentLang = currentLang === "en" ? "ar" : "en";
  const html = document.documentElement;
  html.setAttribute("data-lang", currentLang);
  html.setAttribute("dir", currentLang === "ar" ? "rtl" : "ltr");
  html.setAttribute("lang", currentLang);
  applyI18n();
  // Re-render table headers for direction
  renderInboxTable(allEmails);
}

// Switch between views
function switchView(view) {
  document.querySelectorAll(".view").forEach(v => v.classList.add("hidden"));
  document.querySelectorAll(".nav-item").forEach(n => n.classList.remove("active"));

  document.getElementById(`view-${view}`).classList.remove("hidden");
  document.getElementById(`nav-${view}`).classList.add("active");

  const t = i18n[currentLang];
  document.getElementById("page-title").textContent = view === "dashboard" ? t.page_dashboard : t.page_inbox;

  if (view === "inbox") loadInbox();
}

// Nav click setup
document.querySelectorAll(".nav-item").forEach(item => {
  item.addEventListener("click", e => {
    e.preventDefault();
    switchView(item.dataset.view);
  });
});

// ==============================
// Stats loading
// ==============================
async function loadStats() {
  try {
    const res = await fetch(`${API}/api/stats`);
    if (!res.ok) return;
    const data = await res.json();

    animateCounter("stat-total-val", data.total);
    animateCounter("stat-replied-val", data.replied);
    animateCounter("stat-pending-val", data.pending);
    document.getElementById("stat-rate-val").textContent = data.reply_rate + "%";
    document.getElementById("pending-badge").textContent = data.pending;

    renderChart(data.categories);
  } catch (err) {
    console.warn("Stats not available:", err.message);
  }
}

// Animated number counter
function animateCounter(id, target) {
  const el = document.getElementById(id);
  let start = parseInt(el.textContent) || 0;
  const step = Math.ceil(Math.abs(target - start) / 20) || 1;
  const dir = target >= start ? 1 : -1;
  const timer = setInterval(() => {
    start += dir * step;
    if ((dir === 1 && start >= target) || (dir === -1 && start <= target)) {
      start = target; clearInterval(timer);
    }
    el.textContent = start;
  }, 30);
}

// ==============================
// Chart
// ==============================
const CHART_COLORS = ["#3b82f6","#ef4444","#8b5cf6","#10b981","#6b7280"];
const CAT_KEYS = ["Support Request","Complaint","General Inquiry","Sales/Partnership","Spam"];

function renderChart(categories) {
  const ctx = document.getElementById("categoryChart").getContext("2d");
  const labels = categories.map(c => c.category);
  const values = categories.map(c => c.count);
  const colors = labels.map((l, i) => CHART_COLORS[CAT_KEYS.indexOf(l)] ?? CHART_COLORS[i % CHART_COLORS.length]);

  if (chart) chart.destroy();
  chart = new Chart(ctx, {
    type: "doughnut",
    data: {
      labels,
      datasets: [{ data: values, backgroundColor: colors, borderWidth: 0, hoverOffset: 6 }]
    },
    options: {
      responsive: true, maintainAspectRatio: true,
      plugins: {
        legend: { display: false },
        tooltip: {
          callbacks: {
            label: ctx => ` ${ctx.label}: ${ctx.raw}`
          },
          backgroundColor: "#1a2235", titleColor: "#f1f5f9",
          bodyColor: "#94a3b8", borderColor: "rgba(255,255,255,0.1)", borderWidth: 1
        }
      },
      cutout: "72%",
    }
  });

  // Custom legend
  const legend = document.getElementById("chart-legend");
  legend.innerHTML = labels.map((l, i) => `
    <div class="legend-item">
      <span class="legend-dot" style="background:${colors[i]}"></span>
      <span>${l}: ${values[i]}</span>
    </div>
  `).join("");
}

// ==============================
// Inbox
// ==============================
async function loadInbox() {
  const params = buildFilterParams();
  try {
    const res = await fetch(`${API}/api/emails?${params}`);
    allEmails = await res.json();
    renderInboxTable(allEmails);
    document.getElementById("filter-count").textContent = `${allEmails.length} email(s)`;
  } catch (err) {
    console.warn("Inbox load failed:", err.message);
  }
}

// Load recent 5 for dashboard
async function loadRecent() {
  try {
    const res = await fetch(`${API}/api/emails`);
    const all = await res.json();
    const recent = all.slice(0, 5);
    const tbody = document.getElementById("recent-tbody");
    tbody.innerHTML = recent.map(e => emailRowHtml(e, true)).join("");
    attachRowClicks("recent-tbody");
  } catch (err) {
    console.warn("Recent load failed:", err.message);
  }
}

function buildFilterParams() {
  const cat = document.getElementById("filter-category").value;
  const lang = document.getElementById("filter-language").value;
  const status = document.getElementById("filter-status").value;
  const p = new URLSearchParams();
  if (cat) p.set("category", cat);
  if (lang) p.set("language", lang);
  if (status) p.set("status", status);
  return p.toString();
}

function applyFilters() { loadInbox(); }

function renderInboxTable(emails) {
  const tbody = document.getElementById("inbox-tbody");
  const empty = document.getElementById("inbox-empty");

  if (!emails || emails.length === 0) {
    tbody.innerHTML = "";
    empty.classList.remove("hidden");
    return;
  }
  empty.classList.add("hidden");
  tbody.innerHTML = emails.map(e => emailRowHtml(e, false)).join("");
  attachRowClicks("inbox-tbody");
}

function emailRowHtml(e, compact) {
  const date = new Date(e.received_at).toLocaleDateString(currentLang === "ar" ? "ar-EG" : "en-US", {
    month: "short", day: "numeric", hour: "2-digit", minute: "2-digit"
  });
  const catBadge = categoryBadge(e.category);
  const stBadge = statusBadge(e.status);
  const lang = `<span class="badge-lang">${e.language === "ar" ? "🇦🇪 AR" : "🇺🇸 EN"}</span>`;

  if (compact) {
    return `<tr data-id="${e.id}">
      <td class="td-sender">${escHtml(e.sender)}</td>
      <td class="td-subject">${escHtml(e.subject)}</td>
      <td>${catBadge}</td>
      <td>${stBadge}</td>
    </tr>`;
  }
  return `<tr data-id="${e.id}">
    <td class="td-sender">${escHtml(e.sender)}</td>
    <td class="td-subject">${escHtml(e.subject)}</td>
    <td>${catBadge}</td>
    <td>${lang}</td>
    <td>${stBadge}</td>
    <td style="color:var(--text-secondary); white-space:nowrap">${date}</td>
  </tr>`;
}

function attachRowClicks(tbodyId) {
  document.querySelectorAll(`#${tbodyId} tr[data-id]`).forEach(row => {
    row.addEventListener("click", () => openEmailDrawer(parseInt(row.dataset.id)));
  });
}

// ==============================
// Email Drawer
// ==============================
async function openEmailDrawer(id) {
  currentEmailId = id;
  document.getElementById("email-drawer").classList.add("open");
  document.getElementById("drawer-overlay").classList.add("open");
  document.getElementById("drawer-subject").textContent = "Loading...";
  document.getElementById("drawer-body-text").textContent = "";
  document.getElementById("reply-textarea").value = "";
  document.getElementById("btn-send").disabled = false;

  try {
    const res = await fetch(`${API}/api/emails/${id}`);
    const email = await res.json();

    // Detect if Arabic content, apply RTL to body panel
    const isAr = email.language === "ar";
    document.getElementById("drawer-body-text").style.direction = isAr ? "rtl" : "ltr";
    document.getElementById("reply-textarea").style.direction = isAr ? "rtl" : "ltr";
    document.getElementById("reply-textarea").style.fontFamily = isAr ? "var(--font-ar)" : "var(--font-en)";

    document.getElementById("drawer-subject").textContent = email.subject || "(no subject)";
    document.getElementById("drawer-meta").innerHTML = `
      <span>${escHtml(email.sender)}</span>
      <span>•</span>
      ${categoryBadge(email.category)}
      ${statusBadge(email.status)}
      <span class="badge-lang">${isAr ? "🇦🇪 AR" : "🇺🇸 EN"}</span>
    `;
    document.getElementById("drawer-body-text").textContent = email.body;

    // Show latest reply
    if (email.replies && email.replies.length > 0) {
      const latest = email.replies[email.replies.length - 1];
      document.getElementById("reply-textarea").value = latest.reply_body;
      if (email.status === "replied") {
        document.getElementById("btn-send").disabled = true;
      }
    }
  } catch (err) {
    showToast("Failed to load email", "error");
  }
}

function closeDrawer() {
  document.getElementById("email-drawer").classList.remove("open");
  document.getElementById("drawer-overlay").classList.remove("open");
  currentEmailId = null;
}

// Send reply
async function sendReply() {
  if (!currentEmailId) return;
  const btn = document.getElementById("btn-send");
  btn.disabled = true;
  btn.querySelector("span").textContent = "Sending...";

  try {
    const res = await fetch(`${API}/api/emails/${currentEmailId}/send`, { method: "POST" });
    const data = await res.json();
    showToast(data.message === "Sent" ? "✓ Reply sent successfully!" : "Failed to send", data.message === "Sent" ? "success" : "error");
    if (data.message === "Sent") {
      loadStats(); loadRecent();
    } else {
      btn.disabled = false;
    }
  } catch {
    showToast("Send failed", "error");
    btn.disabled = false;
  }
  btn.querySelector("span").textContent = i18n[currentLang].btn_send;
}

// Save draft reply
async function saveEdit() {
  if (!currentEmailId) return;
  const body = document.getElementById("reply-textarea").value;
  try {
    await fetch(`${API}/api/emails/${currentEmailId}/reply`, {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ reply_body: body })
    });
    showToast("✓ Draft saved", "success");
  } catch {
    showToast("Save failed", "error");
  }
}

// ==============================
// Process inbox manually
// ==============================
async function triggerProcess() {
  const btn = document.getElementById("btn-process");
  btn.style.opacity = "0.6";
  btn.querySelector("span").textContent = "Processing...";
  try {
    await fetch(`${API}/api/process`, { method: "POST" });
    showToast("✓ Inbox processed!", "success");
    await loadStats();
    await loadRecent();
    if (!document.getElementById("view-inbox").classList.contains("hidden")) {
      loadInbox();
    }
  } catch {
    showToast("Could not reach API", "error");
  }
  btn.style.opacity = "1";
  btn.querySelector("span").textContent = i18n[currentLang].btn_process;
}

// ==============================
// Helpers
// ==============================
function categoryBadge(cat) {
  const map = {
    "Support Request": "cat-support",
    "Complaint": "cat-complaint",
    "General Inquiry": "cat-general",
    "Sales/Partnership": "cat-sales",
    "Spam": "cat-spam",
  };
  return `<span class="badge-cat ${map[cat] || 'cat-general'}">${escHtml(cat)}</span>`;
}

function statusBadge(status) {
  const map = { pending: "status-pending", replied: "status-replied", failed: "status-failed" };
  const icons = { pending: "⏳", replied: "✓", failed: "✕" };
  return `<span class="badge-status ${map[status] || ''}">${icons[status] || ''} ${status}</span>`;
}

function escHtml(str) {
  return (str || "").replace(/[&<>"']/g, m => ({ "&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;" }[m]));
}

function showToast(msg, type = "") {
  const t = document.getElementById("toast");
  t.textContent = msg;
  t.className = `toast ${type} show`;
  setTimeout(() => t.classList.remove("show"), 3000);
}

// ==============================
// Init
// ==============================
async function init() {
  applyI18n();
  await loadStats();
  await loadRecent();
  // Auto-refresh every 60s
  setInterval(() => { loadStats(); loadRecent(); }, 60000);
}

init();
