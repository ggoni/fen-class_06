# Task Plan: Google ADK Web Simulator (2025 Edition)

This plan breaks down the implementation of the "Google ADK Web Simulator" into granular, testable steps, strictly following the `specs.md` and SOLID principles. The goal is to produce a single-cell Python script for Google Colab.

## Phase 1: Foundation & UI Styling

- [ ] **Task 1: Define Design System & CSS**
  - **Objective:** Create the CSS constant string that defines the look and feel (Material Design 3).
  - **Specs:** 
    - Variables for colors: `#1a73e8` (Primary), `#f8f9fa` (Background), etc. 
    - Styles for `.header`, `.card`, `.btn-disabled`, `.log-console`, `.progress-bar`.
  - **Output:** A Python string `STYLE_SHEET` containing the CSS.
  - **Validation:** Render the CSS in a notebook cell using `IPython.display.HTML` and verify no syntax errors.

- [ ] **Task 2: Implement UI Header Component**
  - **Objective:** Create a function/method to generate the HTML for the application header.
  - **Specs:** 
    - Text: "Agent Development Kit (ADK)", Badge: "PREVIEW 2025".
    - Logo area (Text "G" or SVG).
  - **Output:** A function `render_header() -> str` returning HTML.
  - **Validation:** Display the result of `render_header()` in a notebook and check visual alignment.

## Phase 2: Application State & Logic Core

- [ ] **Task 3: Define Application State Manager**
  - **Objective:** Create a class to manage the application's lifecycle states.
  - **Specs:** 
    - States: `INITIAL`, `DATA_LOADED`, `JUDGE_CONFIGURED`, `RUNNING`, `COMPLETED`.
    - Methods to check current state and validate transitions.
  - **Output:** `class AppState` with state constants and a `current_state` property.
  - **Validation:** Instantiate `AppState`, verify initial state, change state manually, and verify updates.

- [ ] **Task 4: Implement Mock Data Structures**
  - **Objective:** Define the structures for the Agent and the Simulation Dataset.
  - **Specs:**
    - `AgentConfig`: Name="Agente de Reembolsos V2", Model="Gemini 2.0 Flash".
    - `Dataset`: Metadata for "gold_set_v4.csv" (20 cases).
  - **Output:** `class MockData` or dictionary structures.
  - **Validation:** Inspect the data objects and ensure all required fields (Name, Policy, Case Count) are present.

## Phase 3: Interactive Widget Components

- [ ] **Task 5: Initialize Control Panel Widgets**
  - **Objective:** Create the `ipywidgets` buttons for user interaction.
  - **Specs:**
    - `btn_load_dataset`: "📥 Cargar Golden Dataset" (Enabled).
    - `btn_config_judge`: "⚙️ Configurar Juez IA" (Disabled).
    - `btn_run_audit`: "▶️ EJECUTAR AUDITORÍA" (Disabled).
  - **Output:** A container (VBox/HBox) with these three buttons having appropriate initial styles/disabled states.
  - **Validation:** Display the widget container; check that only the first button is clickable.

- [ ] **Task 6: Initialize Status & Log Widgets**
  - **Objective:** Create widgets for visual feedback and logging.
  - **Specs:**
    - `progress_bar`: `FloatProgress` (0 to 100).
    - `log_output`: `widgets.Output` with a specific height/scroll style.
  - **Output:** Widget instances for progress and logs.
  - **Validation:** Write a test message to `log_output` and update `progress_bar` value to 50% to verify visibility.

## Phase 4: Event Handling & Simulation Logic

- [ ] **Task 7: Implement "Load Dataset" Action**
  - **Objective:** Handle the click on Button 1.
  - **Specs:**
    - Simulate delay (1s).
    - Log success message.
    - Update State to `DATA_LOADED`.
    - Enable Button 2, Disable Button 1, Change Button 1 Icon to ✅.
  - **Output:** A handler function attached to `btn_load_dataset.on_click`.
  - **Validation:** Click the button; verify log message appears and Button 2 becomes enabled.

- [ ] **Task 8: Implement "Configure Judge" Action**
  - **Objective:** Handle the click on Button 2.
  - **Specs:**
    - Require State `DATA_LOADED`.
    - Simulate delay (1s).
    - Log instantiation message.
    - Update State to `JUDGE_CONFIGURED`.
    - Enable Button 3 (Primary Blue), Disable Button 2.
  - **Output:** A handler function attached to `btn_config_judge.on_click`.
  - **Validation:** Perform Step 1, then Click Button 2; verify log message and Button 3 state.

- [ ] **Task 9: Implement Simulation Loop Structure**
  - **Objective:** Create the core loop for the audit simulation (Button 3 logic Part A).
  - **Specs:**
    - Loop 20 times.
    - Asynchronous wait (`await asyncio.sleep` or `time.sleep` with display updates).
    - Update progress bar on each step.
  - **Output:** An `async` method `run_simulation()`.
  - **Validation:** Run the method; observe the progress bar filling up smoothly over appx 3-5 seconds.

- [ ] **Task 10: Implement Simulation Result Generation**
  - **Objective:** Generate probabilistic results for each step in the loop (Button 3 logic Part B).
  - **Specs:**
    - Groundedness (96% success rate).
    - Correctness (92% success rate).
    - Log entry for each case: "Case #X: Eval OK (ms)".
    - Calculate Running Score.
  - **Output:** Logic inside the simulation loop to generate and store metrics.
  - **Validation:** Run simulation; check logs for 20 entries and verify a final score is calculated.

## Phase 5: Dashboard & Final Assembly

- [ ] **Task 11: Create Results Dashboard Renderer**
  - **Objective:** Generate the final HTML report card.
  - **Specs:**
    - "Verdict": Start/Fail based on >90%.
    - 3 Columns: Fidelidad, Adherencia, Costo.
    - "Failure Analysis" example if applicable.
  - **Output:** A function `render_dashboard(metrics) -> str` returning HTML.
  - **Validation:** Call function with mock metrics (e.g., 95% score) and display the HTML to verify the visual layout.

- [ ] **Task 12: Main Application Assembly**
  - **Objective:** Combine all components into the final `GoogleADKSimulator` class and script structure.
  - **Specs:**
    - Ensure all code resides in one class/closure (for single-cell requirement).
    - `run()` method to display the main layout.
    - Error handling `try-except`.
  - **Output:** The complete, unified Python script.
  - **Validation:** Copy the entire script into a new cell, run it, and perform the full user flow (Start -> Run -> Result) without errors.
