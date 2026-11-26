# Transistor-to-Qubit Learning Framework

An educational Streamlit project for exploring classical transistor switching and, in later modules, logic gates and quantum circuits.

## Run locally

```bash
python -m pip install -r requirements.txt
streamlit run app.py
```

Module A requires an internet connection to load CircuitJS. The app starts a small local reverse proxy on `127.0.0.1:8765` so the controller page and CircuitJS share an origin, as required by CircuitJS's documented JavaScript interface. Keep port 8765 free.

## Module A: Transistor Switching

Module A has four controls:

- `Vin`: input voltage, 0 to 5 V
- `VCC`: supply voltage, 3 to 12 V
- `RB`: base resistor, 1 kΩ to 10 kΩ
- `RC`: collector/load resistor, 220 Ω to 2.2 kΩ

The circuit is simulated by CircuitJS. The displayed base current, collector current, base-emitter voltage, collector-emitter voltage, transistor region, and LED state are read from the CircuitJS element API rather than the simplified Python estimate. The circuit's maximum timestep is set to 10 microseconds.

Changing a slider does not reload the browser page or replace the iframe. Instead, the controller imports the updated circuit into the existing CircuitJS instance. CircuitJS reinitializes the circuit state when values are changed, so simulation time may restart from zero after an update.

CircuitJS is an open-source project under the GNU GPL; its upstream source and documentation are available at https://github.com/pfalstad/circuitjs1 and https://www.falstad.com/circuit/doc/js-interface.html. This project proxies the upstream web assets at runtime rather than bundling a modified copy.

## Project layout

- `app.py`: Streamlit app and module navigation
- `modules/transistor.py`: Module A page
- `modules/logic_gates.py`: Module B page, gate logic and truth tables
- `modules/quantum.py`: Module C introduction and three-tab layout
- `modules/common.py`: starts the local server, shared by A and B
- `modules/comparison.py`: Module D's NOT-vs-X demonstration and classical/quantum noise lab
- `core/comparison_engine.py`: reusable classical switching and quantum-channel simulation helpers
- `core/circuitjs_proxy.py`: local server that serves `assets/` pages and proxies CircuitJS (same origin is required by CircuitJS's JavaScript interface)
- `assets/module_a.html`: Module A controls, live CircuitJS embed, and measurement reader
- `assets/gate_sim.html`: Module B live gate circuits (one `GATES` registry)
- `assets/common.js`: CircuitJS loading code shared by both pages
- Module C has four tabs: Intro, Quantum Gates, CNOT & Entanglement, and Measurement. Intro explains computational basis states, statevectors, probability amplitudes, and the transistor-to-qubit mapping. Quantum Gates uses Qiskit to prepare |0⟩ or |1⟩, apply X/H/Z gates in sequence, draw the circuit, and display the resulting statevector and computational-basis probabilities. The Measurement tab provides state preparation, shot-based measurement, theoretical-versus-observed frequencies, and a measurement-collapse demonstration.
- Module D is the concluding comparison. It starts with a side-by-side classical NOT versus quantum X experiment, then compares simplified classical voltage-noise and quantum error/decoherence models using an interactive noise-strength slider. The equations reference is collapsed by default so the visual experiment stays in the foreground. A final summary connects information representation, operations, measurement, and reliability.

Below the simulator, Module A currently shows three compact key-equation cards for base current, collector current, and collector-emitter voltage. The first two are simplified educational estimates (the standalone Python model that used to live in `core/transistor_model.py` was removed as unused); the VCE card uses the junction-voltage identity VCE = VBE − VBC and displays live junction-voltage readings. These explanations are separate from the actual CircuitJS measurements.

## Module B: Logic Gates

Module B provides an interactive explorer for NOT, AND, OR, NAND, NOR, and XOR gates. Select a gate, toggle the binary inputs, view the current output, and inspect the selected gate's truth table. An expandable comparison table shows the outputs of all six gates for every two-input combination. The logic is implemented locally in Python and does not require an external simulator or network access.

The NOT, AND, OR, NAND and NOR gates also show a live transistor circuit (BJT NOT inverter; series-BJT AND; parallel-BJT OR; series-BJT NAND and parallel-BJT NOR with the output above the transistors) in CircuitJS, with the output shown as an LED. All Module B simulators come from one page, `assets/gate_sim.html`, which holds a `GATES` registry (one entry per gate: title, notes, output function, circuit). Switching gates or toggling inputs swaps the circuit inside the existing CircuitJS instance without reloading. To add a gate, add a registry entry there and add its name and iframe height to `SIM_HEIGHTS` in `modules/logic_gates.py`. Restart the Streamlit app after editing `core/circuitjs_proxy.py`; edits to the files in `assets/` are picked up on page refresh.


## Module C: Quantum Simulator

The Quantum Gates tab maintains an ordered gate sequence in Streamlit session state. It uses Qiskit `QuantumCircuit` and `Statevector` to compute the result, with a graphical circuit diagram and a text fallback if Matplotlib circuit rendering is unavailable. The environment pins Qiskit to 1.4.5 to remain compatible with the existing NumPy 1.26.x / SciPy 1.13.x scientific Python stack.

The Measurement tab models ideal computational-basis measurement. It compares theoretical probabilities with sampled shot frequencies and demonstrates collapse followed by a repeated measurement. It does not model hardware noise; the conceptual noise comparison lives in Module D.

## Tests

Install the test runner once, then run the automated checks from the project root:

```bash
python -m pip install pytest
python -m pytest -q
```

The tests also require the packages in `requirements.txt`.
