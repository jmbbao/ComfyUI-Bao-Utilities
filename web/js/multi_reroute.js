import { app } from "../../../scripts/app.js";

const NODE_NAME = "BaoReroute";

function syncBaoRerouteSlots(node) {
    if (!node) return;
    if (!node.inputs) node.inputs = [];
    if (!node.outputs) node.outputs = [];

    let lastActiveIndex = -1;
    const scanLen = Math.max(node.inputs.length, node.outputs.length);
    for (let i = 0; i < scanLen; i++) {
        const hasInputLink = node.inputs[i]?.link != null;
        const hasOutputLinks = Array.isArray(node.outputs[i]?.links) && node.outputs[i].links.length > 0;
        if (hasInputLink || hasOutputLinks) {
            lastActiveIndex = i;
        }
    }

    const desiredCount = Math.max(1, lastActiveIndex + 2);

    while (node.inputs.length < desiredCount) {
        const n = node.inputs.length + 1;
        node.addInput(`input_${n}`, "*");
    }

    while (node.outputs.length < desiredCount) {
        const n = node.outputs.length + 1;
        node.addOutput(`output_${n}`, "*");
    }

    while (node.inputs.length > desiredCount) {
        const lastIdx = node.inputs.length - 1;
        if (node.inputs[lastIdx].link == null) {
            node.removeInput(lastIdx);
        } else {
            break;
        }
    }

    while (node.outputs.length > desiredCount) {
        const lastIdx = node.outputs.length - 1;
        const links = node.outputs[lastIdx].links;
        if (!links || links.length === 0) {
            node.removeOutput(lastIdx);
        } else {
            break;
        }
    }

    for (let i = 0; i < desiredCount; i++) {
        const slotNum = i + 1;
        const inp = node.inputs[i];
        const out = node.outputs[i];

        inp.name = `input_${slotNum}`;
        out.name = `output_${slotNum}`;
        inp.label = `in ${slotNum}`;
        out.label = `out ${slotNum}`;

        const isConnected = inp.link != null;
        if (isConnected && app.graph) {
            const link = app.graph.links[inp.link];
            const originNode = link ? app.graph.getNodeById(link.origin_id) : null;
            const originSlot = originNode?.outputs?.[link.origin_slot];
            const slotType = originSlot?.type || inp.type || "*";

            inp.type = slotType;
            out.type = slotType;
        } else {
            inp.type = "*";
            out.type = "*";
        }
    }

    if (typeof node.computeSize === "function" && Array.isArray(node.size)) {
        const computedSize = node.computeSize();
        node.setSize([Math.max(node.size[0], computedSize[0]), Math.max(node.size[1], computedSize[1])]);
    }
    node.setDirtyCanvas(true, true);
}

app.registerExtension({
    name: "Bao.Reroute.DynamicSlots",
    async nodeCreated(node) {
        if (node.comfyClass !== NODE_NAME && node.type !== NODE_NAME) return;

        setTimeout(() => syncBaoRerouteSlots(node), 10);

        const origOnConnectionsChange = node.onConnectionsChange;
        node.onConnectionsChange = function (type, slotIndex, connected, link_info, ioSlot) {
            const res = origOnConnectionsChange?.apply(this, arguments);
            setTimeout(() => syncBaoRerouteSlots(this), 0);
            return res;
        };

        const origOnConfigure = node.onConfigure;
        node.onConfigure = function () {
            const res = origOnConfigure?.apply(this, arguments);
            setTimeout(() => syncBaoRerouteSlots(this), 10);
            return res;
        };
    },
});
