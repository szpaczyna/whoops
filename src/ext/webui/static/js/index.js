import { API } from "./api.js";

function showAlert(message, type = "success") {
  const alertContainer = document.querySelector("#error-container");
  alertContainer.innerHTML = "";

  const div = document.createElement("div");
  div.className = `alert alert-${type} mt-2`;
  div.role = "alert";
  div.textContent = message;
  alertContainer.appendChild(div);
}

document.addEventListener("DOMContentLoaded", () => {
  const wait = document.querySelector(".wait");
  const importBtn = document.getElementById("import-button");
  const scheduleBtn = document.getElementById("schedule-button");
  const unscheduleBtn = document.getElementById("unschedule-button");

  importBtn.addEventListener("click", async () => {
    importBtn.disabled = true;
    wait.style.visibility = "visible";

    const result = await API.importNow();
    showAlert(result.message, result.success ? "success" : "danger");

    importBtn.disabled = false;
    wait.style.visibility = "hidden";


    fetchImportStatus();
  });

  scheduleBtn.addEventListener("click", async () => {
    const hour = document.getElementById("hour-input").value;
    const minute = document.getElementById("minute-input").value || "0";

    const result = await API.scheduleImport(hour, minute);
    showAlert(result.message, result.success ? "success" : "danger");
    fetchImportStatus();
  });

  unscheduleBtn.addEventListener("click", async () => {
    const result = await API.deleteSchedule();
    showAlert(result.message, result.success ? "success" : "danger");
    fetchImportStatus();
  });

  fetchImportStatus({ prefill: true });
  startPolling();
  window.addEventListener("beforeunload", () => clearInterval(statusInterval));
});


function pad(value) {
  return String(value).padStart(2, "0");
}

function renderAuthorization(authorization) {
  const container = document.getElementById("auth-alert");
  container.replaceChildren();
  if (!authorization || authorization.ok) return;

  const div = document.createElement("div");
  div.className = "alert alert-warning mt-2";
  div.role = "alert";
  div.append(
    authorization.reason
      ? `Whoop rejected the saved token (${authorization.reason}). Imports stop until you `
      : "Whoops is not authorized with Whoop yet. ",
  );
  const link = document.createElement("a");
  link.href = "/authorize";
  link.className = "alert-link";
  link.textContent = authorization.reason ? "authorize again" : "Authorize";
  div.append(link, ".");
  container.append(div);
}

function renderLastError(lastError) {
  document.getElementById("last-error").textContent = lastError ?? "";
  document.getElementById("last-error-item").style.display = lastError ? "" : "none";
}

function renderSchedule(schedule, prefill) {
  const label = document.getElementById("schedule-label");
  const unscheduleBtn = document.getElementById("unschedule-button");

  if (schedule) {
    label.textContent = `Daily import: ${pad(schedule.hour)}:${pad(schedule.minute)} UTC`;
    unscheduleBtn.style.display = "";
  } else {
    label.textContent = "No daily import";
    unscheduleBtn.style.display = "none";
  }

  if (prefill && schedule) {
    document.getElementById("hour-input").value = schedule.hour;
    document.getElementById("minute-input").value = schedule.minute;
  }
}

async function fetchImportStatus({ prefill = false } = {}) {
  const result = await API.getImportStatus();

  if (!result.success) {
    console.error(result.message);
    return;
  }

  const { backlog, last_status, last_error, authorization, schedule } = result.data;
  renderSchedule(schedule, prefill);
  renderAuthorization(authorization);
  renderLastError(last_error);

  const backlogBadge = document.getElementById("backlog-badge");
  const statusBadge = document.getElementById("status-badge");

  backlogBadge.textContent = backlog ?? 0;
  statusBadge.textContent = last_status ?? "N/A";

  if (backlog > 0) {
    backlogBadge.classList.remove("badge-primary");
    backlogBadge.classList.add("badge-warning");
  } else {
    backlogBadge.classList.remove("badge-warning");
    backlogBadge.classList.add("badge-primary");
  }
}

let statusInterval;

function startPolling() {
  let running = false;

  statusInterval = setInterval(async () => {
    if (running) return;
    running = true;
    await fetchImportStatus();
    running = false;
  }, 5000);
}

