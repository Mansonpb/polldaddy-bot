<div align="center">

# Crowdsignal / Polldaddy Automated Voter (PoC)

**A Proof-of-Concept (PoC) headless browser automation script built in Python.**

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue?style=flat-square&logo=python)](https://www.python.org/)
[![Playwright](https://img.shields.io/badge/Playwright-Automated-2EAD33?style=flat-square&logo=playwright)](https://playwright.dev/python/)
[![License](https://img.shields.io/badge/License-MIT-gray?style=flat-square)](#)

[Disclaimer](#legal--ethical-disclaimer) • [Architecture](#architecture) • [Core Features](#core-features) • [Installation & Usage](#installation--usage)

</div>

---

> [!WARNING]  
> ### Legal & Ethical Disclaimer
> **This repository is provided strictly for educational and security research purposes.** 
> The code herein demonstrates potential vulnerabilities in frontend AES-obfuscation and IP-based rate-limiting systems. The authors do not encourage, condone, or support the use of this tool to manipulate real-world polling data, bypass Terms of Service, or launch denial-of-service attacks against Crowdsignal or affiliated publishers. Use this codebase at your own risk.

---

This script was developed as a technical Proof-of-Concept to explore how modern web architectures (specifically Crowdsignal/`poll.fm`) defend against automated traffic. 

It demonstrates how abandoning the frontend host wrapper, managing headless rendering engines, and establishing isolated ephemeral sessions can bypass AES-obfuscated token generation and traditional cookie-based tracking.

---

## Technical Vectors (Core Features)

<table width="100%">
  <tr>
    <td width="50%">
      <h3>DOM & Cryptographic Resolution</h3>
      <p>Instead of mapping standard HTTP <code>requests</code> to reverse-engineer continuously shifting backend encryption algorithms, it uses Playwright in a <code>headless=True</code> state to natively execute the AES-obfuscated JavaScript payloads built into modern Crowdsignal endpoints.</p>
    </td>
    <td width="50%">
      <h3>Host-Bypass Routing</h3>
      <p>Demonstrates the vulnerability of embedding widgets. By driving the headless browser directly to the target database root (<code>poll.fm/{id}</code>), it entirely bypasses the primary news publisher's ad-network tracking loops, paywall blocks, and scroll-activation bot mitigations.</p>
    </td>
  </tr>
  <tr>
    <td width="50%">
      <h3>Ephemeral Sandbox Isolation</h3>
      <p>Every iteration runs within a pristine <code>browser.new_context()</code>. Once an iteration concludes, the context is permanently annihilated—completely wiping all cache files, tracking cookies, and fingerprint tokens. This demonstrates how easily stateful browser tracking can be defeated, forcing the server to fall back entirely on network-layer (IP) rate-limiting.</p>
    </td>
    <td width="50%">
      <h3>Network Interceptor Handlers</h3>
      <p>Sets listeners directly on the browser's hidden network pipeline (<code>page.expect_response()</code>) to verify the actual HTTP <code>302 Found</code> redirect URI (<code>msg=voted</code> / <code>msg=revoted</code>), proving that UI-layer success/failure states are easily bypassed or ignored.</p>
    </td>
  </tr>
</table>

---

## Architecture

The script supports dynamic terminal configurations, allowing for multi-candidate matrix processing. It builds an array sequence and dispatches randomized micro-delays between multi-stage checkbox interactions to observe backend rate-limiting thresholds.

```mermaid
graph TD
    A[User CLI Boot Sequence] -->|Defines Target Array| B(Initialize Playwright)
    B -->|headless=True| C{Ephemeral Context Loop}
    
    C -->|Bypass Wrappers| D[Goto: poll.fm/Target]
    D --> E[Iterate Target Array]
    E -->|Interact | F[Extract Target DOM Locator]
    F -->|0.5s Micro-Delay| G[Toggle Checkbox Node]
    G --> H[Submit DOM Node 'Vote']
    
    H -->|Trigger Network Intercept| I{HTTP Pipeline Listener}
    I -->|Location Header Check| J[302 Redirect Check]
    
    J -->|msg=voted| K[Log Success: 200/302]
    K --> L[context.close]
    
    J -->|msg=revoted / 429| M[Log Rate Limit Warning]
    M --> N[60-Second Cooldown Trigger]
    
    L --> C
    N --> C
    
    classDef listener fill:#1e1e1e,stroke:#333,stroke-width:2px,color:#fff;
    class I,J listener;
```

---

## Setup for Laboratory Execution

### 1. Prerequisites
You must have [Python 3.8+](https://www.python.org/downloads/) installed. Ensure that **Add to PATH** is checked at the bottom of the very first installation screen.

### 2. Environment Setup
Open a terminal in the directory containing `vote_bot.py` and install the requisite dependencies:

```shell
# Install the Playwright Python library
pip install playwright

# Download the isolated Headless Chromium engine
python -m playwright install chromium
```

### 3. Targeting Your Test Environment
Before running the PoC, adjust the target pointer in the script.
1. Open `vote_bot.py` in any text editor.
2. Locate `URL = "https://poll.fm/...` near the top of the file.
3. Replace the URL with the direct backend link to your authorized test poll.

> **A Note on Terminology:** The source code and prompts use terms like "Player" and "Roster". This derives from early testing environments targeting fictional "Athlete of the Week" poll datasets. The logic applies universally to any standard Crowdsignal deployment.

### 4. Execution Standard
Run the script natively from your terminal:
```shell
python vote_bot.py
```

### Troubleshooting Network Blocks
If your IP address begins returning shadowbans or rate-limit kicks from the remote server, the terminal will log a `WARNING` and the script will self-pause for 60 seconds to observe penalty-box decay behavior. Manually cycling your VPN network interface to generate a clean IP address will immediately clear the block.
