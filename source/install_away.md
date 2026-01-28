# IdentiFace – Desktop Installation Guide (Windows)

## Status (January 27, 2026)

We cannot build the Windows desktop installer as described below at this time. The current codebase has dependency compatibility issues that prevent PyInstaller from producing a working executable. Specifically, PyInstaller hits bytecode analysis errors in the ML libraries, so packaging is infeasible without significant refactoring or switching to an alternative packaging method.

This document now serves as the intended target experience and build plan, not the current implementation.


This document describes the intended target for packaging **IdentiFace** as a **native Windows desktop application**, providing a standard PC software experience (installer wizard, shortcuts, uninstall support).

---

## 🎯 Objective

Deliver IdentiFace as a **click-to-install desktop application** so that:

* Users do **not** need Python
* Users do **not** use the terminal
* Installation feels like Chrome / VS Code / Zoom
* The application runs fully **offline**

---

## 🧩 High-Level Packaging Flow

```
Python Application (GUI + ML Core)
        ↓
PyInstaller (Executable Build)
        ↓
IdentiFace.exe
        ↓
Inno Setup (Installer Wizard)
        ↓
IdentiFace-Setup.exe
```

---

## 🖥️ User Installation Experience (End-User Flow)

### Step 1: Download Installer

User downloads:

```
IdentiFace-Setup.exe
```

---

### Step 2: Launch Installer

User double-clicks the installer.

**Window Title:**

> IdentiFace Setup Wizard

Buttons:

* Next
* Cancel

---

### Step 3: Information / License Screen (Optional)

Displayed text example:

> IdentiFace runs fully offline and does not transmit any user data.

User clicks:

* I Agree → Next

---

### Step 4: Choose Installation Location

Default directory:

```
C:\Program Files\IdentiFace\
```

User may:

* Accept default
* Browse and select another folder

---

### Step 5: Shortcut Selection

Installer provides checkboxes:

* ✅ Create Desktop Shortcut
* ✅ Create Start Menu Shortcut

(Both enabled by default)

---

### Step 6: Installation Progress

Installer actions:

* Copies application executable
* Copies ML model files
* Creates application folders
* Registers uninstall entry

Progress bar displayed.

---

### Step 7: Finish Installation

Finish screen options:

* ✅ Launch IdentiFace
* ⬜ View README

User clicks **Finish**.

---

### Step 8: First Application Launch

User launches IdentiFace via:

* Desktop shortcut OR
* Start Menu

Application opens normally with GUI.

No terminal. No setup steps.

---

## 🧠 Internal Runtime Behavior (Developer View)

When IdentiFace starts:

1. Configuration is loaded
2. Face detection and embedding models are loaded locally
3. Local database is initialized
4. GUI is rendered
5. (Optional) Local API service starts in background

All processing occurs **offline**.

---

## 🛠️ Build Process (Developer Steps)

### Step 1: Build Executable with PyInstaller

Command:

```bash
pyinstaller --onefile --windowed main.py --name IdentiFace
```

Output:

```
dist/IdentiFace.exe
```

This executable contains:

* Python runtime
* Application code
* ML dependencies
* GUI logic

---

### Step 2: Create Installer Using Inno Setup

Inno Setup compiles the installer wizard.

Conceptual configuration:

```
[Setup]
AppName=IdentiFace
AppVersion=1.0
DefaultDirName={pf}\IdentiFace
DefaultGroupName=IdentiFace
OutputBaseFilename=IdentiFace-Setup

[Files]
Source: "IdentiFace.exe"; DestDir: "{app}"

[Icons]
Name: "{commondesktop}\IdentiFace"; Filename: "{app}\IdentiFace.exe"
Name: "{group}\IdentiFace"; Filename: "{app}\IdentiFace.exe"
```

This enables:

* Desktop shortcut creation
* Start menu shortcut
* Control Panel uninstall entry

---

## 🗑️ Uninstallation Flow

Users can uninstall IdentiFace via:

> Control Panel → Programs → Uninstall

Uninstaller:

* Removes application files
* Removes shortcuts
* Cleans registry entries

(Optional: preserve user data if configured)

---

## 📸 Recommended README Additions

Add a section titled **Desktop Installation** with:

* Screenshot of installer welcome screen
* Screenshot of desktop shortcut
* Screenshot of running application

This reinforces that IdentiFace is **shipped software**, not a demo.

---

## 🧑‍💼 Interview-Ready Description

> “IdentiFace is packaged as a native Windows desktop application with a standard installer, desktop shortcuts, and uninstall support, enabling offline deployment for non-technical users.”

---

## 🚫 What Is Explicitly Avoided

* No cloud services
* No Python environment setup
* No terminal usage
* No runtime downloads

---

## ✅ Final Outcome

IdentiFace behaves like a professional desktop application:

* Easy installation
* Clean user experience
* Offline execution
* Enterprise-ready presentation

This completes the final delivery stage of the project.