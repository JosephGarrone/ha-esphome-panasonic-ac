// Hides the small history graph that the ESPHome v3 web UI draws behind every
// numeric sensor (a faint line with its min and max as stray numbers on the right).
// Loaded as web_server js_include, which needs `local: false`. If the UI ever
// renames the element, this simply does nothing.
customElements.whenDefined("esp-entity-chart").then(() => {
  const Chart = customElements.get("esp-entity-chart");
  Chart.prototype.render = function () {
    return null;
  };
  // Charts already on the page clear on their next reading; clear them now too.
  const clear = (root) => {
    root.querySelectorAll("*").forEach((el) => {
      if (el.localName === "esp-entity-chart") el.requestUpdate();
      if (el.shadowRoot) clear(el.shadowRoot);
    });
  };
  clear(document);
});
