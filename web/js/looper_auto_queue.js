import { app } from "../../../scripts/app.js";
import { api } from "../../../scripts/api.js";

const TARGET_NODE_CLASS = "LoadImageFolderLooper";
const REQUEUE_DELAY_MS = 400;

let pendingTimer = null;
let interrupted = false;
let lastRequeuedPromptId = null;

function clearPendingTimer() {
  if (pendingTimer !== null) {
    clearTimeout(pendingTimer);
    pendingTimer = null;
  }
}

function getLooperNode(nodeId) {
  const nodes = app.graph?._nodes ?? [];
  return nodes.find(
    (n) =>
      String(n.id) === String(nodeId) &&
      (n.comfyClass === TARGET_NODE_CLASS || n.type === TARGET_NODE_CLASS)
  );
}

function isAutoQueueEnabled(node) {
  const widget = node?.widgets?.find((w) => w.name === "auto_queue_loop");
  if (widget) return Boolean(widget.value);
  return node?.properties?.auto_queue_loop ?? true;
}

function extractHasMore(output) {
  const raw = output?.has_more;
  if (Array.isArray(raw)) return Boolean(raw[0]);
  if (typeof raw === "boolean") return raw;
  return true; // Si no viene en ui, no bloqueamos por defecto
}

async function queueNextPrompt(promptId) {
  if (interrupted) return;
  if (promptId && lastRequeuedPromptId === promptId) return;
  lastRequeuedPromptId = promptId ?? null;

  if (typeof app.queuePrompt === "function") {
    await app.queuePrompt(0, 1);
    return;
  }

  if (typeof api.queuePrompt === "function") {
    const graphData = await app.graphToPrompt();
    await api.queuePrompt(0, graphData);
  }
}

function attachToggleWidget(node) {
  if (!node) return;
  node.properties = node.properties || {};
  const initialValue = node.properties.auto_queue_loop ?? true;

  if (!node.widgets?.some((w) => w.name === "auto_queue_loop")) {
    node.addWidget("toggle", "auto_queue_loop", initialValue, (value) => {
      node.properties.auto_queue_loop = Boolean(value);
      if (!node.properties.auto_queue_loop) {
        clearPendingTimer();
      }
    });
  }
}

app.registerExtension({
  name: "Looper.AutoQueue",

  setup() {
    const origInterrupt = api.interrupt?.bind(api);
    if (origInterrupt) {
      api.interrupt = async (...args) => {
        interrupted = true;
        clearPendingTimer();
        return origInterrupt(...args);
      };
    }

    api.addEventListener("execution_start", () => {
      interrupted = false;
    });

    api.addEventListener("execution_interrupted", () => {
      interrupted = true;
      clearPendingTimer();
    });

    api.addEventListener("execution_error", () => {
      interrupted = true;
      clearPendingTimer();
    });

    api.addEventListener("executed", (event) => {
      const detail = event?.detail;
      if (!detail || interrupted) return;

      const node = getLooperNode(detail.node);
      if (!node) return;

      if (!isAutoQueueEnabled(node)) {
        clearPendingTimer();
        return;
      }

      if (!extractHasMore(detail.output)) {
        clearPendingTimer();
        return;
      }

      clearPendingTimer();
      const promptId = detail.prompt_id;
      pendingTimer = setTimeout(() => {
        pendingTimer = null;
        queueNextPrompt(promptId).catch((err) => {
          console.error("[Looper.AutoQueue] Error al re-encolar:", err);
        });
      }, REQUEUE_DELAY_MS);
    });
  },

  nodeCreated(node) {
    if (node.comfyClass === TARGET_NODE_CLASS || node.type === TARGET_NODE_CLASS) {
      setTimeout(() => attachToggleWidget(node), 10);
    }
  },

  beforeRegisterNodeDef(nodeType, nodeData) {
    if (nodeData.name !== TARGET_NODE_CLASS) return;

    const origOnNodeCreated = nodeType.prototype.onNodeCreated;
    nodeType.prototype.onNodeCreated = function () {
      const r = origOnNodeCreated?.apply(this, arguments);
      attachToggleWidget(this);
      return r;
    };
  },
});
