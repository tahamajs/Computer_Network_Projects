# 🔍 HW5 — ICMP Pinger & Traceroute

[![Python](https://img.shields.io/badge/Python-3.8+-blue)](https://www.python.org/)

> **🎯 Goal**: Implement ICMP pinger and traceroute tools, analyze network diagnostics, and provide detailed answers to homework questions.

---

## 📋 Table of Contents

- [Overview](#overview)
- [Technologies Used](#technologies-used)
- [Prerequisites](#prerequisites)
- [Installation/Setup](#installationsetup)
- [Usage/Run Instructions](#usagerun-instructions)
- [Repository Layout](#repository-layout)
- [Results/Outputs](#resultsoutputs)
- [Diagrams](#diagrams)
- [Authors](#authors)
- [Troubleshooting](#troubleshooting)

---

## Overview

This folder contains the assignment files for CN Homework 5, focusing on ICMP protocol implementation for network diagnostics. Includes pinger and traceroute implementations, analysis of packet structures, and comprehensive answers to conceptual and computational questions.

## Technologies Used

- **Python 3**: For ICMP implementation and network tools.

## Prerequisites

- Python 3.8+

## Installation/Setup

No special installation required. Ensure Python is available.

## Usage/Run Instructions

### Run Pinger

From `starter_code/`:

```bash
python3 pinger.py <host>
```

### Run Traceroute

```bash
python3 traceroute.py <host>
```

### Review Answers

Check `answers/` for detailed solutions.

## Repository Layout

| Folder | Description |
| ------ | ----------- |
| `description/` | Assignment PDF and resources |
| `starter_code/` | Implementation scripts |
| `answers/` | Written answers per question |

## Results/Outputs

- **Scripts**: Working pinger and traceroute.
- **Answers**: Conceptual and computational solutions.
- **Report**: Final results summary.

## Diagrams

Network diagrams for traceroute paths and ICMP packet structures (refer to HW5.pdf).

## Authors

- Taha Majlesi

## Troubleshooting

- **Permission issues**: Run with sudo for raw sockets.
- **Timeouts**: Check network connectivity.

---

This README provides a complete guide to HW5. For further assistance, refer to the main repository README.
