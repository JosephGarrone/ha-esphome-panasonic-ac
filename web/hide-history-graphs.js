// Hides the small history graph that the ESPHome v3 web UI draws behind every
// numeric sensor (a faint line with its min/max as stray numbers on the right).
// Loaded after the UI as web_server js_include; does nothing if the UI changes.
const Chart = customElements.get("esp-entity-chart");
if (Chart) {
  Chart.prototype.render = function () {
    return null;
  };
  // Charts already on the page are cleared on their next reading; clear them now too.
  const clear = (root) => {
    root.querySelectorAll("*").forEach((el) => {
      if (el.localName === "esp-entity-chart") el.requestUpdate();
      if (el.shadowRoot) clear(el.shadowRoot);
    });
  };
  clear(document);
}
