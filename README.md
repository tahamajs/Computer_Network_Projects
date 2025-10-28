# Computer Networks Course Repository 📚

## 📁 Project Structure

This repository contains all materials for the Computer Networks course, organized systematically for easy navigation.

```
CN/
├── 01_Study_Materials/      📖 Course learning materials
│   ├── Books/              - Course textbooks and reference materials
│   ├── Slides/             - Lecture slides and presentations
│   └── Lecture_Notes/      - Additional notes and materials
│
├── 02_Assignments/          📝 Course assignments
│   ├── Homeworks/          - All homework assignments (HW1, HW2, ...)
│   └── Computer_Assignments/ - Computer assignments (CA1, CA2, ...)
│
├── 03_Past_Courses/        🕒 Previous semester materials
│   ├── CN-Spring02/        - Materials from Spring 2022
│   └── HWs_last_term/      - Past term homework samples
│
├── 04_Resources/           📚 Additional resources
│   ├── Reports/            - Research reports and papers
│   └── CN Source/         - Source code and examples
│
└── 05_Archive/             📦 Archived files
    ├── Zip_files/          - Compressed archives
    └── pdf_converter_env/  - Python virtual environment
```

## 📂 Current Content Overview

### Study Materials (01_Study_Materials/)

- **Books/**: PDF textbooks including Kurose, Peterson & Davie, etc.
- **Slides/**: Lecture presentations for all chapters
- **Lecture_Notes/**: Additional study materials

### Assignments (02_Assignments/)

- **Homeworks/HW2/**: Web server implementation
  - `webserver.py` - Basic HTTP server
  - `webserver_multithreaded.py` - Multithreaded server
  - `test_client.py` - HTTP test client
  - Beautiful HTML test pages
- **Computer_Assignments/**: P4 learning assignments and network programming

## 🎯 Recent Work

### HW2 - Web Server Implementation

Complete implementation of Question 10:

- ✅ Basic HTTP/1.1 web server
- ✅ Multithreaded server for concurrent requests
- ✅ HTTP test client
- ✅ Modern HTML test pages
- ✅ Full error handling (404 pages)
- ✅ English documentation

**Files**:

- `webserver.py` - Single-threaded server
- `webserver_multithreaded.py` - Concurrent request handling
- `test_client.py` - Command-line HTTP client
- `HelloWorld.html`, `index.html` - Test pages

## 🚀 Quick Start

### Running the Web Server

```bash
# Basic server
cd 02_Assignments/Homeworks/HW2
python3 webserver.py

# Multithreaded server
python3 webserver_multithreaded.py
```

### Testing with Browser

```
http://localhost:6789/HelloWorld.html
http://localhost:6789/index.html
```

### Using Test Client

```bash
python3 test_client.py localhost 6789 HelloWorld.html
```

## 📖 Course Topics

This repository covers:

- Network layer and routing
- Transport layer (TCP/UDP)
- Application layer protocols (HTTP, FTP, SMTP)
- Socket programming
- Web server implementation
- Network security basics

## 🛠️ Technologies Used

- **Python** - Socket programming
- **HTTP/1.1** - Web protocols
- **TCP/IP** - Network protocols
- **Threading** - Concurrent programming
- **HTML/CSS** - Web interfaces

## 📝 Notes

- All code is fully documented in English
- Follows best practices for academic projects
- Production-ready implementations
- Comprehensive error handling

## 📅 Course Information

- **Course**: Computer Networks
- **Semester**: Fall 2025
- **Institution**: University
- **Language**: English

## 🤝 Contributing

This is an academic project repository. All assignments are submitted work.

## 📄 License

This repository contains academic coursework. Use responsibly.

---

**Last Updated**: October 2025  
**Organization**: Systematic folder structure with numbered prefixes for easy navigation
