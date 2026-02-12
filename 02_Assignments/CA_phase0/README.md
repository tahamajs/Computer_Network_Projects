# 📚 CA_phase0 — Network Topology Design and Evaluation

[![P4](https://img.shields.io/badge/P4-Programming-blue)](https://p4.org/) [![LaTeX](https://img.shields.io/badge/LaTeX-Typesetting-red)](https://www.latex-project.org/)

> **🎯 Goal**: Design and evaluate a network topology, analyzing its behavior under specific traffic scenarios using P4 programmable switches and document findings in a comprehensive LaTeX report.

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

This directory contains the course project deliverables for CA_phase0 (Computer Networks). The project implements the assignment described in `description/CN_Fall04_P1.pdf` and documents the design, experiments and results in `repor/`. The repository includes the original assignment, a P4 switch installation guide (Persian), LaTeX source for the report, figures, and packaged artifacts.

The assignment asks to design and evaluate a network/topology and analyze behavior under specific traffic scenarios. The work in this folder includes LaTeX report source and figures used to describe the design and results, final compiled report (PDF), P4 switch installation instructions used when the exercise required programmable-switch experiments.

Read `description/CN_Fall04_P1.pdf` to see the assignment statement and required deliverables.

## Technologies Used

- **P4 Programming Language**: For programmable switch implementation.
- **BMv2 (Behavioral Model)**: Software switch for P4 programs.
- **LaTeX**: For report generation with Persian support.
- **NS-2** (optional): Network simulator if used in experiments.

## Prerequisites

Minimum environment:

- Unix-like OS (Linux recommended for P4; macOS can work for LaTeX and some tools).
- LaTeX toolchain: `pdflatex` or `latexmk` for building the report.
- If running programmable-switch experiments (P4/BMv2):
  - Python 3
  - Build tools: `gcc`, `g++`, `make`, `cmake`
  - Libraries: `libboost-dev`, `libpcap-dev`, `libprotobuf-dev`, `protobuf-compiler`
  - Thrift (required by BMv2 control tools)
  - pkg-config, bison, flex, libtool, automake, autoconf
  - `p4c` compiler and BMv2 (behavioral-model) / simple_switch or v1model targets
  - (Optional) Mininet for topology emulation

Note: Exact package names depend on your distribution. The Persian PDF in `description/` provides an installation recipe.

## Installation/Setup

### LaTeX Setup

Install LaTeX toolchain:

```bash
# Ubuntu
sudo apt install texlive-latex-recommended texlive-xetex latexmk

# macOS
brew install basictex
```

### P4 / BMv2 Installation

Follow the Persian installation guide in `description/دستورالعمل نصب نرم افزار سوئیچ p4.pdf` or high-level steps:

1. Install system packages:

   ```bash
   sudo apt update && sudo apt install -y build-essential cmake git python3 python3-pip libpcap-dev libboost-dev protobuf-compiler libprotobuf-dev automake libtool libffi-dev pkg-config bison flex
   ```

2. Install or build `p4c` (P4 compiler) and dependencies.
3. Build and install behavioral-model (BMv2).
4. Install Mininet if needed.

## Usage/Run Instructions

### Build the Report

1. Create a backup of the LaTeX source:

   ```bash
   cp repor/CN_Proj_CA0/main.tex repor/CN_Proj_CA0/main.tex.bak
   ```

2. Change to the LaTeX source folder:

   ```bash
   cd repor/CN_Proj_CA0
   ```

3. Build the PDF:

   ```bash
   latexmk -pdf main.tex
   ```

4. Output: `CN_Proj_CA0.pdf` in `repor/`.

### Reproduce Experiments

1. Read `description/CN_Fall04_P1.pdf` for requirements.
2. Open `repor/CN_Proj_CA0.pdf` for implementation details.
3. Set up P4 toolchain as above.
4. Run experiments and collect metrics (throughput, packet loss, delay, fairness).

## Repository Layout

| Folder/File | Description |
| ----------- | ----------- |
| `description/` | Assignment and installation guides |
| `repor/` | LaTeX source, compiled PDF, archives |
| `README.md` | This file |

Detailed:

- `description/CN_Fall04_P1.pdf` — Assignment description.
- `description/دستورالعمل نصب نرم افزار سوئیچ p4.pdf` — P4 installation guide (Persian).
- `repor/CN_Proj_CA0/` — LaTeX source and figures.
- `repor/CN_Proj_CA0.pdf` — Compiled report.

## Results/Outputs

- **Report PDF**: `repor/CN_Proj_CA0.pdf` with methodology, results, and figures.
- **Packaged Archives**: `repor/CN_Proj_CA0.zip`, etc.

## Diagrams

If applicable, network topology diagram (refer to the report PDF for specific topologies designed).

## Authors

- Taha Majlesi
- Kiarash Khorasani

## Troubleshooting

- If LaTeX build fails, check `.log` file produced by LaTeX and restore from `.bak`.
- For P4 issues, ensure all dependencies are installed as per the guide.
- Common packages: See the example apt command in prerequisites.

---

This README provides a complete guide to the CA_phase0 project. For further assistance, refer to the main repository README.
