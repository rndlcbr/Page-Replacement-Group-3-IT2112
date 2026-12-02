# PageX

### Interactive Page Replacement Simulator and Performance Evaluation Using FIFO, LRU, and Optimal Algorithms

**PageX** is an interactive operating-system memory management simulator built in pure Python 3 and Tkinter. Featuring a modern cyber-indigo glassmorphic interface, PageX lets students and developers simulate, visualize, and compare **FIFO**, **LRU**, and **Optimal** page replacement algorithms step by step with zero third-party dependencies.

---

## ✨ Key Features

* **Three Classic Page Replacement Algorithms**:
  * **FIFO (First-In, First-Out):** Replaces the page that has been in memory the longest.
  * **LRU (Least Recently Used):** Replaces the page that has not been used for the longest period of time in the past.
  * **Optimal:** Replaces the page that will not be used for the longest period of time in the future.
* **Smart Input & Validation**:
  * Accepts comma- or space-separated non-negative whole numbers.
  * Auto-formats input by turning a spacebar press after a digit into `, `.
  * Enforces frame limits (`1` to `20` frames) and blocks invalid or empty strings with clear error dialogs.
* **Step-by-Step Execution Trace**:
  * Displays **Step**, **Page**, **Frames** state, color-coded **HIT** (green) / **FAULT** (red) badges, and exact replacement **Action**.
  * Instant switching between **FIFO**, **LRU**, and **Optimal** result tabs without re-running.
* **Expanded Pop-Out View**: Dedicated resizable window (`Pop Out`) for inspecting long reference strings and large frame counts (up to 20 frames).
* **Real-Time Performance Summary**: Automatically computes **Page Faults**, **Page Hits**, **Hit / Fault Ratio**, and **Final Frames**.

---

## 📁 Project Structure

```text
PageX/
├── main.py            # Application entry point
├── app.py             # Main dashboard UI and expanded Pop-Out window
├── algorithms.py      # Input parser, Step dataclass, and FIFO / LRU / Optimal engines
├── ui_components.py   # Custom vector icons, glassmorphic cards, pills, and trace table renderer
├── theme.py           # Color palette constants and algorithm descriptions
└── README.md          # Project documentation
```

---

## 🚀 Getting Started

### Prerequisites

* **Python 3.8 or higher**
* **Tkinter** (included by default with standard Python installations on Windows and macOS; on Debian/Ubuntu Linux, install via `sudo apt install python3-tk`)
* **Zero external pip packages required**

### How to Run

1. **Clone or download** the repository and navigate into the project directory:
   ```bash
   cd PageX
   ```
2. **Launch the application**:
   ```bash
   python main.py
   ```
   *(On macOS/Linux, you may need to use `python3 main.py`.)*

---

## 📖 User Guide

1. **Enter the Page Reference String**:
   * Type whole numbers separated by commas or spaces in the **Page Reference String** field (e.g., `1, 2, 3, 4, 1, 2, 5`). Pressing `Space` after a number automatically inserts `, `.
2. **Set the Number of Frames**:
   * Use the up (`⌃`) and down (`⌄`) controls in **Number of Frames** to select between `1` and `20` memory frames.
3. **Select an Algorithm**:
   * Choose **FIFO**, **LRU**, or **Optimal** in the **Select Algorithm** card. A brief explanation of the selected replacement policy appears underneath.
4. **Run the Simulation**:
   * Click **Run Simulation** (or press `Enter`).
5. **Inspect the Simulation Result**:
   * Review the frame-by-frame table showing **Step**, **Page**, **Frames** (`—` denotes an empty frame), **Status** (`HIT` or `FAULT`), and **Action**.
   * Switch between the **FIFO**, **LRU**, and **Optimal** tabs above the table to compare traces, or click **Pop Out** for a full-screen trace view.
6. **Evaluate the Summary Panel**:
   * Check the right-hand **Summary** card for total **Page Faults**, **Page Hits**, **Hit / Fault Ratio**, and **Final Frames**.

---

## 🧪 Verified Test Cases

| Test Case | Scenario / Input | Expected & Actual Behavior | Status |
| :--- | :--- | :--- | :---: |
| **TC-01** | Valid Input (`1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5`, Frames = `3`) | FIFO: 3 Hits / 9 Faults (25% / 75%); LRU: 2 Hits / 10 Faults (17% / 83%); Optimal: 5 Hits / 7 Faults (42% / 58%). | ✅ Passed |
| **TC-02** | Frame Count Spin Box Limits (`1` to `20`) | Spin box stops at minimum `1` and maximum `20`; both boundary limits execute properly. | ✅ Passed |
| **TC-03** | Non-Numeric Input (`1, 2, A, 3`, Frames = `3`) | Rejects `"A"` and displays `"Page references must be whole numbers separated by commas or spaces."` | ✅ Passed |
| **TC-04** | Empty Reference String (`(empty)`, Frames = `3`) | Blocks simulation and displays `"Enter a page-reference string first."` | ✅ Passed |
| **TC-05** | Repeated Page References (`1, 2, 1, 2, 3, 1`, Frames = `3`) | Counts already-loaded pages as `HIT` (3 Hits / 3 Faults, 50% / 50% across all algorithms). | ✅ Passed |
| **TC-06** | Minimum Valid Frame Count (`1, 2, 1, 3`, Frames = `1`) | Single frame replaces on every differing request (0 Hits / 4 Faults, 0% / 100%). | ✅ Passed |

---

## 👥 Development Team & Course Info

* **Institution:** Batangas State University – The National Engineering University (Alangilan Campus)
* **College:** College of Informatics and Computing Sciences (CICS)
* **Course:** PT 101 – Platform Technologies (Final Project)
* **Block & Term:** IT-2112 | 1st Semester, A.Y. 2026–2027
* **Instructor:** Sir Joseph Cortez

### Developers

| Name | Role |
| :--- | :--- |
| **Cabrera, Dwyane Lloyd** | Project Manager / Fullstack Developer |
| **Basbas, Krystal Charmie** | Frontend Developer |
| **Gonzalez, Jeus** | Frontend Developer |
| **Ramirez, Fatima** | Backend Developer |