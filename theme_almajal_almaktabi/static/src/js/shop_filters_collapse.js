/** @odoo-module **/

// Make the shop sidebar filter sections (Categories, Tags, each attribute
// such as "Legs" / "Duration", and Price Range) collapsible. Only the
// dedicated chevron button toggles the section — clicking the title text
// is inert. The chevron is rendered with an inline Unicode character and
// inline styles so it shows up even before the theme SCSS finishes
// loading.

const FILTER_HEADING_SELECTORS = [
    ".o_categories_collapse_title",
    ".o_products_attributes_title",
    "#o_wsale_price_range_option > label",
    ".js_attributes h6:not(.o_categories_collapse_title)",
    "#wsale_products_attributes_collapse h6",
];

let _uid = 0;
const _newId = () => `o_almajal_filter_collapse_${++_uid}`;

function _wireSection(heading) {
    // The collapsible body sits as the next element sibling of the host
    // heading (<h6> or <label>).
    const host = heading.closest("h6, label") || heading;

    // Drop any extra chevrons left over from a previous pass before
    // we either short-circuit or re-inject one.
    const existing = host.querySelectorAll(":scope > .o_almajal_filter_toggle");
    for (let i = 1; i < existing.length; i++) {
        existing[i].remove();
    }
    if (host.dataset.almajalCollapseReady || existing.length === 1) {
        host.dataset.almajalCollapseReady = "1";
        return;
    }

    let body = host.nextElementSibling;
    if (!body) {
        return;
    }

    // Bootstrap's collapse needs a block-level container to animate. The
    // Price Range slider is a bare <input type="range"> — wrap it in a
    // div so the collapse target behaves like every other section body.
    if (body.tagName === "INPUT") {
        const wrap = document.createElement("div");
        wrap.className = "o_almajal_filter_body";
        body.parentNode.insertBefore(wrap, body);
        wrap.appendChild(body);
        body = wrap;
    }

    // Default: only the Categories section is open on first paint;
    // every other section starts collapsed.
    const isCategories = heading.classList.contains("o_categories_collapse_title");

    const collapseId = body.id || _newId();
    body.id = collapseId;
    body.classList.add("collapse");
    if (isCategories) {
        body.classList.add("show");
    } else {
        body.classList.remove("show");
    }

    // Build a stand-alone chevron button — only this element toggles the
    // collapse. The heading text is left non-interactive. Uses an inline
    // SVG chevron (points up when expanded, rotates 180° when collapsed).
    const chevron = document.createElement("button");
    chevron.type = "button";
    chevron.className = "o_almajal_filter_toggle";
    chevron.setAttribute("data-bs-toggle", "collapse");
    chevron.setAttribute("data-bs-target", "#" + collapseId);
    chevron.setAttribute("aria-expanded", isCategories ? "true" : "false");
    chevron.setAttribute("aria-controls", collapseId);
    chevron.setAttribute("aria-label", "Toggle section");
    // chevron.innerHTML =
    //     '<svg width="20" height="20" viewBox="0 0 20 20" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">' +
    //     '<path d="M10 5.99997C9.41668 5.99997 8.83335 6.22497 8.39168 6.66663L2.95835 12.1C2.71668 12.3416 2.71668 12.7416 2.95835 12.9833C3.20002 13.225 3.60002 13.225 3.84168 12.9833L9.27502 7.54997C9.67502 7.14997 10.325 7.14997 10.725 7.54997L16.1583 12.9833C16.4 13.225 16.8 13.225 17.0417 12.9833C17.2833 12.7416 17.2833 12.3416 17.0417 12.1L11.6083 6.66663C11.1667 6.22497 10.5833 5.99997 10 5.99997Z" fill="currentColor"/>' +
    //     "</svg>";
    chevron.style.cssText = [
        "background: transparent",
        "border: 0",
        "padding: 0",
        "margin-inline-start: auto",
        "line-height: 0",
        "cursor: pointer",
        "color: #212121",
        "display: inline-flex",
        "align-items: center",
        "justify-content: center",
        "transition: transform 0.2s ease",
        // Initial rotation reflects the open/collapsed state above.
        isCategories ? "transform: rotate(0deg)" : "transform: rotate(180deg)",
    ].join(";");

    // Make the heading host lay out as a single row matching the design
    // mock: title flush left, icon flush right.
    host.classList.add("o_almajal_filter_heading");
    host.style.display = "flex";
    host.style.alignItems = "center";
    host.style.justifyContent = "space-between";
    host.style.gap = "0.5rem";
    host.style.margin = "0";
    host.appendChild(chevron);

    // Flip the chevron between up (open) and down (collapsed).
    body.addEventListener("hide.bs.collapse", () => {
        chevron.style.transform = "rotate(180deg)";
    });
    body.addEventListener("show.bs.collapse", () => {
        chevron.style.transform = "rotate(0deg)";
    });

    host.dataset.almajalCollapseReady = "1";
    heading.dataset.almajalCollapseReady = "1";
}

function init() {
    const headings = document.querySelectorAll(FILTER_HEADING_SELECTORS.join(","));
    if (!headings.length) {
        return;
    }
    headings.forEach(_wireSection);
}

if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
} else {
    init();
}
// Re-run after the website page editor / language switch re-renders the
// sidebar (Odoo sometimes rebuilds the panel without a full reload).
window.addEventListener("hashchange", init);
window.addEventListener("load", init);

// Watch the sidebar (only) for late-arriving sections, e.g. attribute
// groups loaded after an XHR refresh. We only listen for added nodes —
// not class/attribute mutations — otherwise Bootstrap's own .collapsing
// animation classes would re-trigger init() on every frame.
function _attachObserver() {
    if (!("MutationObserver" in window)) return;
    const root =
        document.querySelector("#products_grid_before") ||
        document.querySelector(".js_attributes")?.parentElement ||
        document.querySelector("#wsale_products_attributes_collapse")?.parentElement;
    if (!root) return;
    let scheduled = false;
    const mo = new MutationObserver((records) => {
        const hasAdded = records.some((r) => r.addedNodes && r.addedNodes.length);
        if (!hasAdded || scheduled) return;
        scheduled = true;
        requestAnimationFrame(() => {
            scheduled = false;
            init();
        });
    });
    mo.observe(root, { childList: true, subtree: true });
}
_attachObserver();
document.addEventListener("DOMContentLoaded", _attachObserver);