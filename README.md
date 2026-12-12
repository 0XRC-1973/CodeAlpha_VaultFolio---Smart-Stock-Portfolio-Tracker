# 📈 StockPulse Pro — Smart Stock Portfolio Tracker

**StockPulse Pro** is a modern, light-mode fintech desktop application built with Python and Tkinter for **Task 2 of the CodeAlpha Python Programming Internship**. It allows users to securely log in, manage a personalized stock portfolio using predefined market prices, monitor live portfolio allocation weights, customize their investor profile with a circular avatar, and export financial statements in `.CSV` and `.TXT` formats.

## ✨ Key Features

### 🔐 1. Multi-User Authentication & Local Persistence

* **Split-Screen Auth UI:** Clean fintech sign-in and account creation screens with password visibility toggle (`Show`/`Hide`).

* **SHA-256 Password Hashing:** User credentials are hashed via Python's built-in `hashlib` before saving.

* **Per-User Storage (`stockpulse_users.json`):** Each user's holdings, cash balance, profile details, and avatar path persist across sessions.

* **Built-in Demo Account:** Pre-configured `demo` / `1234` login for instant testing and walkthroughs.

### 📊 2. Interactive Portfolio Dashboard

* **4 Real-Time KPI Cards:** Live tracking of **Portfolio Value**, **Available Cash**, **Total Net Worth**, and **Active Positions**.

* **Visual Portfolio Allocation Bar:** Dynamic color-coded horizontal bar displaying percentage weight across holdings.

* **Smart Order Execution:** Validates stock ticker symbols against the predefined market dictionary, enforces positive share quantities, checks available cash balance, and automatically merges duplicate stock purchases.

* **Sell / Liquidate Controls:** Sell individual positions or liquidate the entire portfolio back into virtual cash.

### 👤 3. Investor Profile & Circular Avatar System

* **Photo Upload & Auto-Orientation:** Supports `.png`, `.jpg`, `.jpeg`, `.webp`, and `.bmp` images with automatic EXIF rotation correction (`ImageOps.exif_transpose`) so mobile photos never appear sideways.

* **Anti-Aliased Circular Cropping:** Uses Pillow (`PIL`) 4x supersampled masking to render crisp circular avatars with an emerald border in both the navigation bar and profile view.

* **Manual Rotate & Remove:** Includes one-click `↻ Rotate` (90° clockwise) and `Remove` controls, plus automatic fallback to user initials if no image is uploaded.

* **Virtual Cash Wallet:** Top up virtual funds (`+$`) anytime from the Account & Wallet Settings panel.

### 📄 4. One-Click Financial Reporting

* **CSV Export (`.csv`):** Generates structured spreadsheet reports containing investor metadata, unit prices, share counts, and total investment value.

* **Text Statement Export (`.txt`):** Produces formatted plain-text financial summaries with timestamps.

## 🛠️ Tech Stack & Libraries Used

| Category | Technology / Module | Purpose | 
| ----- | ----- | ----- | 
| **Core Language** | Python 3.10+ | Application logic, data structures, and file I/O | 
| **Desktop GUI** | `tkinter` & `ttk` | Light-mode fintech interface, tables, and dialogs | 
| **Image Processing** | `Pillow` (`PIL`) | EXIF auto-orientation, circular avatar cropping, rotation | 
| **Security & Storage** | `json`, `hashlib`, `pathlib` | Local user database & SHA-256 credential hashing | 
| **Reporting** | `csv`, `datetime` | Exporting timestamped `.csv` and `.txt` portfolio reports | 

## 🏗️ System Architecture

```
+-----------------------------------------------------------------------+
|                       1. AUTHENTICATION LAYER                         |
|   • Split-Screen Sign In / Sign Up UI                                 |
|   • SHA-256 Credential Verification & User Session Loader             |
+-----------------------------------+-----------------------------------+
                                    |
                                    v
+-----------------------------------------------------------------------+
|                    2. PORTFOLIO & WALLET ENGINE                       |
|   • Hardcoded Market Feed (AAPL, TSLA, GOOGL, MSFT, AMZN, NVDA, etc.) |
|   • Buy/Sell Validation, Cash Balance Checks & Duplicate Merging      |
|   • Dynamic Weight (%) & Net Worth Computation                        |
+-----------------------------------+-----------------------------------+
                                    |
                    +---------------+---------------+
                    v                               v
+-----------------------------------+   +-------------------------------+
|      3. PRESENTATION LAYER        |   |   4. PERSISTENCE & EXPORT     |
|   • 4 KPI Summary Cards           |   |   • stockpulse_users.json     |
|   • Canvas Allocation Bar         |   |   • avatars/<user>_avatar.png |
|   • Circular Avatar & Profile UI  |   |   • .CSV & .TXT Report Export |
+-----------------------------------+   +-------------------------------+

```

## 📁 Project Structure

```
CodeAlpha_StockPortfolioTracker/
├── stock_tracker_gui.pyw      # Main Light-Mode Fintech Desktop Application
├── stockpulse_users.json      # Auto-generated user profiles & portfolio state
├── avatars/                   # Auto-generated folder storing circular user avatars
└── README.md                  # Project documentation

```

## 🚀 Getting Started

### 1. Prerequisites

Ensure you have **Python 3.10 or higher** installed on your system.

### 2. Clone the Repository

```
git clone https://github.com/0XRC-1973/CodeAlpha_VaultFolio---Smart-Stock-Portfolio-Tracker.git

```

### 3. Install Optional Dependency (For Profile Picture Cropping)

```
pip install pillow

```

> *Note: Even if `Pillow` is not installed, the application runs smoothly and falls back to circular user-initial badges.*

### 4. Run the Application

```
python stock_tracker_gui.pyw

```

## 📖 Quick Usage Guide

1. **Login / Sign Up:** Use the pre-loaded demo account (`Username: demo`, `Password: 1234`) or click **Create an account** to register a new investor profile.

2. **Customize Profile:** Switch to the **My Profile** tab in the top navigation bar to upload a profile picture, update your display name/bio, or add virtual funds to your cash wallet.

3. **Build Your Portfolio:** On the **Dashboard**, select a stock ticker (e.g., `AAPL`, `NVDA`, `TSLA`), enter the share quantity, and click **+ Add to Portfolio**.

4. **Analyze & Export:** Monitor your asset distribution on the **Portfolio Allocation Bar**, sell positions anytime, or click **Export .CSV** / **Export .TXT** to save your portfolio statement.

## 💹 Predefined Market Reference Prices

| Ticker | Company | Unit Price (USD) | 
| ----- | ----- | ----- | 
| **AAPL** | Apple Inc. | `$180.00` | 
| **TSLA** | Tesla, Inc. | `$250.00` | 
| **GOOGL** | Alphabet Inc. | `$140.00` | 
| **MSFT** | Microsoft Corporation | `$420.00` | 
| **AMZN** | Amazon.com, Inc. | `$185.00` | 
| **NVDA** | NVIDIA Corporation | `$135.00` | 
| **META** | Meta Platforms, Inc. | `$510.00` | 
| **NFLX** | Netflix, Inc. | `$680.00` | 

## 🎓 Internship Acknowledgment

Developed as part of the **CodeAlpha Python Programming Internship** (Task 2: *Stock Portfolio Tracker*).

* **Repository:** `CodeAlpha_StockPortfolioTracker`

* **Organization:** [@CodeAlpha](https://www.codealpha.tech)

## 📝 License

This project is open-source and available under the [MIT License](LICENSE).
