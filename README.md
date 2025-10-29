# Computer Networks Course Repository 📚

> A comprehensive repository for the Computer Networks course at the University

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-Academic-green.svg)](LICENSE)
[![Status](https://img.shields.io/badge/Status-Active-success.svg)](.)

## 📑 Table of Contents

- [Overview](#overview)
- [Project Structure](#-project-structure)
- [Quick Start](#-quick-start)
- [Assignments](#-assignments)
  - [Homeworks](#homeworks)
  - [Computer Assignments](#computer-assignments)
- [Study Materials](#-study-materials)
- [Prerequisites](#-prerequisites)
- [Installation](#-installation)
- [Usage Examples](#-usage-examples)
- [Technologies](#-technologies-used)
- [Contributing](#-contributing)
- [Resources](#-resources)
- [Troubleshooting](#-troubleshooting)
- [License](#-license)

---

## Overview

This repository contains all materials, assignments, and resources for the Computer Networks course. The repository is organized systematically for easy navigation and learning.

### Key Features

- 📚 Complete course materials (books, slides, notes)
- 💻 Practical assignments (homeworks and computer assignments)
- 🌐 Web server implementation with multithreading
- 📡 P4 programming for network switches
- 🎮 Network programming examples
- 📊 Previous semester materials for reference

---

## 📁 Project Structure

```
CN/
├── 01_Study_Materials/      📖 Course learning materials
│   ├── Books/              - PDF textbooks (Kurose, Peterson & Davie)
│   ├── Slides/             - Chapter slides (CH01, CH2, ...)
│   └── Lecture_Notes/      - Additional study materials
│
├── 02_Assignments/          📝 All coursework
│   ├── Homeworks/
│   │   ├── HW1/           - First homework assignment
│   │   └── HW2/           - Web Server Implementation ⭐
│   └── Computer_Assignments/
│       └── CA1/           - P4 Learning & Network Programming
│
├── 03_Past_Courses/        🕒 Previous semester materials
│   ├── CN-Spring02/       - Spring 2022 materials
│   └── HWs_last_term/     - Past homework samples
│
├── 04_Resources/           📚 Additional resources
│   ├── Reports/            - Research reports and papers
│   └── CN Source/         - Source code examples
│
└── 05_Archive/             📦 Archived files
    ├── Zip_files/          - Compressed archives
    └── pdf_converter_env/  - Python virtual environment
```

---

## 🚀 Quick Start

### 1. Clone the Repository

```bash
git clone <repository-url>
cd CN
```

### 2. Navigate to Current Assignment

```bash
cd 02_Assignments/Homeworks/HW2
```

### 3. Run the Web Server

```bash
# Basic single-threaded server
python3 webserver.py

# Multithreaded server (recommended)
python3 webserver_multithreaded.py
```

### 4. Test the Server

Open your browser and visit:

- http://localhost:6789/index.html
- http://localhost:6789/HelloWorld.html

---

## 📝 Assignments

### Homeworks

#### **HW1** - Introduction Assignment

- **Location**: `02_Assignments/Homeworks/HW1/`
- **Files**: `CA1_final.pdf`, `Template___Student.zip`
- **Status**: Completed ✅

#### **HW2** - Web Server Implementation ⭐

- **Location**: `02_Assignments/Homeworks/HW2/`
- **Question**: Question 10 - HTTP/1.1 Web Server
- **Status**: Fully Implemented ✅

##### Files:

- `webserver.py` - Basic HTTP/1.1 web server
- `webserver_multithreaded.py` - Multithreaded concurrent server
- `test_client.py` - HTTP test client
- `HelloWorld.html` - Beautiful test page
- `index.html` - Server homepage
- `IMPLEMENTATION_SUMMARY.md` - Complete documentation

##### Features:

- ✅ HTTP/1.1 protocol support
- ✅ GET request handling
- ✅ Proper HTTP headers (Content-Type, etc.)
- ✅ File serving (HTML, CSS, JS)
- ✅ 404 error handling
- ✅ Multithreaded concurrent request handling
- ✅ Socket programming with TCP/IP
- ✅ Command-line test client
- ✅ Modern, beautiful HTML test pages

##### How to Use:

```bash
# Start server
cd 02_Assignments/Homeworks/HW2
python3 webserver_multithreaded.py

# Test with browser
# Open: http://localhost:6789/index.html

# Test with command-line client
python3 test_client.py localhost 6789 HelloWorld.html
```

---

### Computer Assignments

#### **CA1** - Network Programming with P4 ⭐

- **Location**: `02_Assignments/Computer_Assignments/CA1/`
- **Status**: In Progress 🚧

##### Components:

1. **Base Codes** (`base_codes/CN-CA1/`)

   - Bomberman game with network support
   - TCP/UDP management
   - Qt-based GUI
   - Multiplayer networking
   - Build files and executables

2. **P4 Learning** (`p4-learning/`)

   - Complete P4 learning environment
   - 20+ example programs
   - Exercises and solutions
   - Documentation and slides

3. **Description** (`description/`)
   - Assignment PDFs (Persian)
   - P4 installation guide
   - CA1 instructions

##### Example Programs in P4:

- IP forwarding
- MAC learning (L2)
- Simple INT (In-band Network Telemetry)
- ECMP (Equal-Cost Multi-Path)
- Source routing
- Stateful firewall
- Metering and policing
- Flowlet switching

##### How to Use P4 Examples:

```bash
cd 02_Assignments/Computer_Assignments/CA1/p4-learning/examples/

# Example: Run IP forwarding example
cd ip_forwarding
make run

# Example: Run MAC learning
cd l2_learning
make run

# Build and test any P4 program
cd <example_name>
make run    # Start mininet
make stop   # Stop mininet
```

---

## 📖 Study Materials

### Books (01_Study_Materials/Books/)

- **Computer Networking: A Top-Down Approach (8th Edition)** - Kurose & Ross
- **Computer Networks: A Systems Approach** - Peterson & Davie
- **Computer Networks (5th Edition)** - MK Systems Approach

### Slides (01_Study_Materials/Slides/)

- **CH01/**: Chapter 1 slides (Network fundamentals)
- **CH2/**: Chapter 2 slides (Application layer)
- Complete lecture presentations in PDF format

### Lecture Notes (01_Study_Materials/Lecture_Notes/)

- Additional study materials
- Extra resources and guides

---

## 🔧 Prerequisites

### Software Requirements

- **Python 3.8+** (for web server and assignments)
- **P4** (for computer assignments)
- **Mininet** (for network simulation)
- **GCC/G++** (for C++ assignments)
- **Qt6** (for GUI applications)
- **Web Browser** (for testing)

### Hardware Requirements

- Modern CPU (multicore recommended)
- 4GB+ RAM
- Network interface card

### Installation

#### Python (if not installed)

```bash
# macOS
brew install python3

# Ubuntu/Debian
sudo apt-get install python3 python3-pip

# Check installation
python3 --version
```

#### P4 Environment (for CA1)

```bash
# Follow the installation guide in:
02_Assignments/Computer_Assignments/CA1/description/
```

---

## 💡 Usage Examples

### Example 1: Running the Web Server

```bash
# Terminal 1: Start the server
cd 02_Assignments/Homeworks/HW2
python3 webserver_multithreaded.py

# Output:
# Server started on port 6789
# Thread MainThread: Waiting for connections...
```

```bash
# Terminal 2: Test with browser
open http://localhost:6789/index.html

# Or test with curl
curl http://localhost:6789/HelloWorld.html
```

```bash
# Terminal 3: Use the test client
python3 test_client.py localhost 6789 index.html
```

### Example 2: Testing Error Handling

```bash
# Test 404 error with curl
curl http://localhost:6789/nonexistent.html

# Expected response:
# HTTP/1.1 404 Not Found
# Connection: close
```

### Example 3: Concurrent Requests

```bash
# Test multithreaded server with multiple clients
for i in {1..5}; do
    python3 test_client.py localhost 6789 HelloWorld.html &
done
wait
```

### Example 4: Running P4 Examples

```bash
# Navigate to P4 example
cd 02_Assignments/Computer_Assignments/CA1/p4-learning/examples/ip_forwarding

# Start mininet
make run

# Test connectivity
mininet> pingall

# Exit mininet
mininet> exit
```

---

## 🛠️ Technologies Used

### Programming Languages

- **Python** - Web server, network programming, scripting
- **P4** - Network switch programming
- **C++** - System programming, Qt applications
- **HTML/CSS/JavaScript** - Web interfaces

### Protocols & Standards

- **HTTP/1.1** - Web protocols
- **TCP/IP** - Transport and network layers
- **UDP** - Datagram protocol
- **Socket API** - Network programming interface

### Tools & Frameworks

- **Threading** - Concurrent programming
- **Socket Programming** - Network communication
- **Qt6** - GUI framework
- **Mininet** - Network emulation
- **BMv2** - P4 software switch

---

## 📚 Resources

### Documentation

- [Web Server Documentation](HomeWorks/HW2/IMPLEMENTATION_SUMMARY.md)
- [Quick Start Guide](QUICK_START.md)
- [Reorganization Summary](REORGANIZATION_SUMMARY.md)

### External Resources

- [P4 Language Tutorial](https://p4.org/specs/)
- [Mininet Documentation](http://mininet.org/)
- [Python Socket Programming](https://docs.python.org/3/library/socket.html)

### Reference Materials

- Computer Networking textbooks in `01_Study_Materials/Books/`
- Lecture slides in `01_Study_Materials/Slides/`
- Past semester materials in `03_Past_Courses/`

---

## 🤝 Contributing

This is an academic project repository containing coursework and submitted assignments.

### Guidelines

- All code is fully documented in English
- Follows best practices for academic projects
- Production-ready implementations
- Comprehensive error handling
- Clean, maintainable code

### Code Style

- Python: PEP 8 compliant
- C++: Standard practices
- Comments: English language
- Documentation: Complete docstrings

---

## 🐛 Troubleshooting

### Common Issues

#### Port Already in Use

```bash
# Error: OSError: [Errno 48] Address already in use

# Solution: Kill the process using port 6789
lsof -ti:6789 | xargs kill -9

# Or change the port in webserver.py
# Edit: serverPort = 6789 → serverPort = 6788
```

#### File Not Found

```bash
# Error: IOError: [Errno 2] No such file or directory

# Solution: Run from the correct directory
cd 02_Assignments/Homeworks/HW2
python3 webserver.py
```

#### Permission Denied

```bash
# Error: Permission denied

# Solution: Make Python scripts executable
chmod +x webserver.py
# Or run with: python3 webserver.py
```

#### Import Errors

```bash
# Error: ModuleNotFoundError

# Solution: Ensure Python 3.8+ is installed
python3 --version  # Should be 3.8 or higher
```

---

## 📊 Course Information

- **Course**: Computer Networks
- **Course Code**: CN
- **Semester**: Fall 2025
- **Institution**: University
- **Language**: English
- **Instructor**: [Name]

---

## ✅ Project Status

### Completed ✓

- ✓ HW1 - Introduction Assignment
- ✓ HW2 - Web Server Implementation
- ✓ Repository reorganization
- ✓ Documentation (English)

### In Progress 🚧

- 🚧 CA1 - P4 Learning and Network Programming

### Planned ⏳

- ⏳ Additional homeworks (HW3, HW4, ...)
- ⏳ Additional computer assignments (CA2, CA3, ...)
- ⏳ Course project

---

## 📄 License

This repository contains academic coursework. Use responsibly.

### Academic Integrity

- All assignments are submitted work
- This repository is for personal study and reference
- Do not plagiarize or copy code
- Follow your institution's academic integrity policies

---

## 📞 Support

For questions about the course materials or assignments, please contact your instructor or teaching assistant.

### Useful Links

- Course materials: `01_Study_Materials/`
- Assignments: `02_Assignments/`
- Documentation: `*.md` files in project root

---

## 🎓 Learning Objectives

By completing this course, you will understand:

1. **Network Protocols**: HTTP, TCP, UDP, IP
2. **Socket Programming**: Creating network applications
3. **Web Servers**: Implementing HTTP servers
4. **Concurrent Programming**: Multithreading for servers
5. **P4 Programming**: Programmable network switches
6. **Network Simulation**: Using tools like Mininet
7. **Protocol Design**: Understanding network protocols

---

## 🔍 Repository Statistics

- **Total Folders**: 5 main directories (01-05)
- **Assignments**: 2 homeworks, 1 computer assignment
- **Languages**: Python, P4, C++
- **Files**: 1000+ files across all directories
- **Documentation**: Complete English documentation
- **Status**: Active development

---

**Last Updated**: October 2025  
**Organization**: Systematic folder structure with numbered prefixes for easy navigation  
**Maintained By**: Student  
**Version**: 1.0.0

---

<div align="center">

Made with ❤️ for Computer Networks Course

[⬆ Back to Top](#computer-networks-course-repository-)

</div>
