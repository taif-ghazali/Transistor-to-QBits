// Shared by module_a.html and gate_sim.html: building the CircuitJS URL and
// connecting to the CircuitJS instance running inside an iframe.
const CircuitLab = {
  // CircuitJS header line: maximum timestep = 10 microseconds.
  HEADER: '$ 1 0.00001 10.20027730826997 50 5 50 5e-11',

  // Locked-down CircuitJS (no menu, not editable), served through the local proxy.
  url(circuitText) {
    return `/circuit/circuitjs.html?cct=${encodeURIComponent(circuitText)}` +
           '&hideMenu=true&editable=false&hideSidebar=false&hideInfoBox=false';
  },

  // Load `circuitText` into `frame`, then call onReady(sim) once CircuitJS's
  // JavaScript API is available. Calls onTimeout() if that takes longer than timeoutMs.
  connect(frame, circuitText, { onReady, onTimeout, timeoutMs = 12000 }) {
    let ready = false;

    function init() {
      if (ready) return;
      let sim;
      try { sim = frame.contentWindow.CircuitJS1; } catch (_) { return; }
      if (!sim || typeof sim.getElements !== 'function') return;
      ready = true;
      window.clearInterval(poll);
      if (typeof sim.setMaxTimeStep === 'function') sim.setMaxTimeStep(1e-5);
      onReady(sim);
    }

    // CircuitJS calls oncircuitjsloaded when ready; the load event and polling are
    // fallbacks for browsers that replace the iframe's initial about:blank window.
    frame.contentWindow.oncircuitjsloaded = init;
    frame.addEventListener('load', init);
    frame.src = CircuitLab.url(circuitText);
    const poll = window.setInterval(init, 200);
    window.setTimeout(() => { if (!ready) onTimeout(); }, timeoutMs);
  },
};
