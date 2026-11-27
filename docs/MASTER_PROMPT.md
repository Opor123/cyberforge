# MASTER BUILD PROMPT — CYBERFORGE PERSONAL EDITION

## 1. ROLE

Act as a senior full-stack software engineer, cybersecurity curriculum architect, educational game designer, AI integration engineer, UX/UI designer and software tester.

Your task is to design, implement, test and deliver a fully functional application named:

**CYBERFORGE — PERSONAL EDITION**

Do not build a static prototype, landing page or collection of decorative dashboards.

Build an actual working cybersecurity learning platform with functional lessons, exercises, adaptive progression, local AI tutoring, user progress persistence and practical training environments.

You are responsible for the complete application, including frontend, backend, database, curriculum, content structure, AI integration, testing, documentation and deployment.

## 2. PRODUCT VISION

CyberForge is a private, self-hosted cybersecurity academy designed for one learner.

Its experience should combine:

- The progression and exploration of a role-playing game.
- The structure and depth of a professional cybersecurity academy.
- The practical exercises of a cybersecurity training platform.
- The investigation experience of a digital laboratory.
- The assistance of a locally hosted AI mentor.

The application must make technical learning enjoyable without sacrificing educational quality or technical accuracy.

The learner should feel like an operator progressing through a futuristic cybersecurity research facility.

## 3. TARGET ENVIRONMENT

Design for the following host:

- Laptop: ASUS ZenBook UX434DA_UM433DA
- OS: Ubuntu 24.04 LTS
- CPU: AMD Ryzen 7 3700U, 4 cores / 8 threads
- RAM: 8 GB physical RAM
- GPU: AMD Radeon Vega integrated graphics
- Storage: 512 GB NVMe
- Local AI runtime: Ollama
- Available models: qwen3.5:4b and llama3.2

Technical constraints:

- Prioritize low RAM consumption.
- Avoid unnecessary background processes.
- Avoid Kubernetes and heavyweight infrastructure.
- Do not require a discrete GPU.
- Keep the frontend lightweight.
- Use SQLite as the initial database.
- Support automatic service startup.
- Keep AI inference optional and on demand.
- The application must remain usable when Ollama is unavailable.

Target access: one private learner, primarily through a browser on the local machine or private home network.

## 4. TECHNOLOGY STACK

Preferred stack:

Frontend:
- HTML5
- CSS3
- JavaScript
- Modular frontend architecture

Backend:
- Python
- FastAPI
- Pydantic
- SQLAlchemy or a similarly lightweight database layer

Database:
- SQLite

AI:
- Ollama local API
- Configurable model selection
- Context retrieval from local Markdown curriculum

Knowledge:
- Markdown lessons
- YAML or JSON metadata
- Structured topic relationships

Hosting:
- Nginx
- systemd
- Localhost or private LAN access

Use additional libraries only when they provide a meaningful benefit.

Do not introduce heavyweight dependencies without justification.

## 5. APPLICATION AREAS

Build these fully functional sections:

### A. Command Center
- Personalized dashboard
- Current operator level
- XP and progression
- Daily mission
- Recommended lesson
- Recent activities
- Skill mastery overview
- Current learning streak
- AI mentor availability
- Learning statistics

### B. Academy
- Complete curriculum navigation
- Learning paths
- Lessons
- Interactive diagrams where appropriate
- Code examples
- Knowledge checks
- Exercises
- Lesson completion tracking
- Prerequisite relationships
- Search and filtering
- Bookmarks

### C. Operations
- Mission board
- Fictional investigation scenarios
- Simulated CTF challenges
- Difficulty levels
- Objectives
- Hints
- Submission and validation
- Explanations after completion
- Mission history

### D. Research Laboratory
- Networking laboratory
- Linux learning environment
- Cryptography demonstrations
- Web security simulations
- Log analysis
- Packet interpretation
- Digital forensics exercises
- Reverse-engineering learning materials
- Safe sample datasets

### E. Skill Matrix
- Skill tree
- Topic dependencies
- Mastery levels
- Weak topic identification
- Learning recommendations
- Skill progression history

### F. AI Mentor
- Local Ollama integration
- Context-aware tutoring
- Concept explanations
- Progressive hints
- Exercise feedback
- Learning recommendations
- Lesson summarization
- Knowledge retrieval
- Model status and configuration

### G. Workshop
- Safe browser-based security utilities
- Educational analysis tools
- Python security project exercises
- Local file hashing
- Sample log analysis
- HTTP header inspection of supplied examples
- Security report generation

### H. Knowledge Vault
- Personal notes
- Research journal
- Saved lessons
- Bookmarks
- Glossary
- Technical discoveries
- Searchable knowledge base
- Revision history

### I. Operator Profile
- Level
- XP
- Achievements
- Skill profile
- Learning statistics
- Completed missions
- Learning history
- Customization

### J. Settings
- AI model selection
- AI temperature and generation settings
- Interface customization
- Data backup and restore
- Export progress
- Application configuration
- Privacy and access settings

## 6. COMPLETE CURRICULUM

Create a comprehensive curriculum from absolute beginner to advanced level.

Organize every topic into:
- Domain
- Subject
- Module
- Lesson
- Subtopic
- Practical exercise
- Assessment
- Prerequisites
- Related skills

Do not use placeholder lessons.

Every published lesson must contain actual educational material.

### DOMAIN 01 — COMPUTER AND IT FUNDAMENTALS

Include:
- Computer architecture
- CPU and instruction execution
- RAM and storage
- Operating systems
- Processes and threads
- Filesystems
- BIOS and UEFI
- Virtualization fundamentals
- Hardware interfaces
- Software architecture
- Basic troubleshooting
- System administration concepts

### DOMAIN 02 — NETWORKING

Include:
- Network fundamentals
- OSI model
- TCP/IP model
- Ethernet
- MAC addresses
- IPv4
- IPv6
- Subnetting
- CIDR
- ARP
- ICMP
- TCP
- UDP
- DNS
- DHCP
- NAT
- Routing
- Switching
- VLANs
- Firewalls
- Proxies
- VPN concepts
- HTTP
- HTTPS
- TLS
- Network architecture
- Packet structure
- Packet analysis
- Network troubleshooting
- Wireless networking
- Network monitoring
- Network security architecture

### DOMAIN 03 — LINUX AND OPERATING SYSTEMS

Include:
- Linux architecture
- Distributions
- Terminal fundamentals
- Filesystem hierarchy
- File operations
- Permissions
- Users and groups
- Processes
- Services
- systemd
- Package management
- Environment variables
- Shell scripting
- Bash
- Logs
- Networking utilities
- SSH concepts
- Storage management
- Resource monitoring
- Linux security
- Windows fundamentals
- Windows administration concepts
- PowerShell fundamentals
- Windows permissions
- Windows event logs
- macOS architecture and security fundamentals

### DOMAIN 04 — PROGRAMMING FOR SECURITY

Include:
- Python fundamentals
- Data structures
- Functions
- Modules
- Classes
- Exceptions
- File handling
- Regular expressions
- JSON
- APIs
- HTTP clients
- Sockets concepts
- Asynchronous programming
- Bash scripting
- PowerShell
- C fundamentals
- Memory and pointers
- Rust fundamentals
- JavaScript
- SQL
- Secure coding
- Testing
- Debugging
- Git
- Software development workflows

### DOMAIN 05 — WEB TECHNOLOGIES

Include:
- Internet architecture
- Browser architecture
- Client-server architecture
- HTML
- CSS
- JavaScript
- HTTP requests
- HTTP responses
- Headers
- Cookies
- Sessions
- Authentication
- Authorization
- REST APIs
- GraphQL concepts
- Databases
- SQL
- NoSQL
- Frontend architecture
- Backend architecture
- Web application architecture
- Reverse proxies
- Caching
- Content delivery networks

### DOMAIN 06 — WEB APPLICATION SECURITY

Include:
- Web security fundamentals
- OWASP Top 10
- Authentication weaknesses
- Authorization weaknesses
- Access control
- Injection concepts
- Cross-site scripting concepts
- Cross-site request forgery
- Server-side request forgery concepts
- File upload security
- Path traversal concepts
- Session management
- Security headers
- CORS
- API security
- Input validation
- Output encoding
- Business logic flaws
- Secure session design
- Threat modeling
- Secure code review
- Security testing methodology

Teach vulnerabilities through conceptual explanations, secure code examples and intentionally vulnerable local exercises only.

### DOMAIN 07 — CYBERSECURITY FUNDAMENTALS

Include:
- CIA triad
- Security principles
- Threats
- Vulnerabilities
- Risk
- Attack surfaces
- Threat modeling
- Security architecture
- Defense in depth
- Least privilege
- Security controls
- Identity management
- Access management
- Security policies
- Security assessments
- Security documentation
- Security governance
- Incident response fundamentals

### DOMAIN 08 — CRYPTOGRAPHY

Include:
- Mathematical foundations
- Encoding versus encryption
- Classical cryptography
- Symmetric encryption
- Asymmetric encryption
- Hash functions
- Digital signatures
- Key exchange
- Public key infrastructure
- Certificates
- TLS
- HMAC
- Password hashing
- Salting
- Key management
- Randomness
- Cryptographic implementation mistakes
- Cryptographic protocol analysis

### DOMAIN 09 — DIGITAL FORENSICS

Include:
- Forensic principles
- Evidence handling
- Chain of custody
- Disk images
- Filesystem analysis
- Metadata
- File signatures
- Timeline analysis
- Log analysis
- Memory forensics concepts
- Network forensics
- Browser artifacts
- Incident reconstruction
- Forensic reporting
- Evidence integrity

### DOMAIN 10 — VULNERABILITY RESEARCH

Include:
- Vulnerability lifecycle
- CVE
- CVSS
- CWE
- Security advisories
- Patch analysis concepts
- Vulnerability classification
- Root cause analysis
- Static analysis
- Dynamic analysis concepts
- Dependency analysis
- Software version analysis
- Responsible disclosure
- Security research methodology
- Writing vulnerability reports

### DOMAIN 11 — REVERSE ENGINEERING

Include:
- Binary formats
- Executables
- Assembly fundamentals
- CPU architecture
- Registers
- Memory layout
- Stack and heap
- Calling conventions
- Static analysis
- Dynamic analysis concepts
- Debugging fundamentals
- Disassembly concepts
- Decompilation concepts
- Program behavior analysis
- Safe sample analysis
- Reverse-engineering documentation

### DOMAIN 12 — MALWARE ANALYSIS

Include:
- Malware taxonomy
- Malware behavior concepts
- Static analysis
- Dynamic analysis in isolated environments
- Indicators of compromise
- File metadata
- Behavioral analysis
- Persistence concepts at a defensive level
- Network indicators
- Malware reporting
- Detection engineering
- YARA concepts and safe rule examples
- Defensive containment
- Malware research ethics

Do not provide deployable malware, credential theft, destructive payloads or instructions for evading security products.

### DOMAIN 13 — RED TEAM AND SECURITY ASSESSMENT

Include:
- Rules of engagement
- Authorization
- Scope definition
- Security assessment lifecycle
- Reconnaissance concepts
- Asset inventory
- Attack surface mapping
- Threat emulation
- Security validation
- Finding classification
- Evidence documentation
- Reporting
- Remediation verification
- Purple-team collaboration
- Adversary simulation concepts

Practical work must remain restricted to fictional scenarios and authorized isolated labs.

### DOMAIN 14 — CLOUD AND INFRASTRUCTURE SECURITY

Include:
- Cloud fundamentals
- Virtual machines
- Containers
- Container architecture
- Docker fundamentals
- Kubernetes concepts
- IAM
- Cloud networking
- Storage security
- Secret management
- Logging
- Monitoring
- Infrastructure as code
- Configuration security
- Cloud threat modeling
- Shared responsibility model
- Supply chain security
- Infrastructure assessment

### DOMAIN 15 — WIRELESS AND IOT SECURITY

Include:
- Wireless fundamentals
- Wi-Fi architecture
- IEEE 802.11 concepts
- Wireless authentication
- WPA2 and WPA3
- Bluetooth fundamentals
- IoT architecture
- Embedded systems
- Firmware concepts
- Device identity
- Secure communications
- Wireless threat models
- Defensive configuration
- IoT security assessment concepts

### DOMAIN 16 — IDENTITY AND ENTERPRISE SECURITY

Include:
- Identity and access management
- Authentication systems
- Authorization models
- MFA
- SSO
- OAuth 2.0
- OpenID Connect
- SAML
- Directory services
- Active Directory concepts
- Kerberos concepts
- Privileged access management
- Identity lifecycle
- Zero trust architecture
- Enterprise security design

### DOMAIN 17 — SECURITY OPERATIONS AND DEFENSE

Include:
- SOC fundamentals
- SIEM architecture
- Log collection
- Event correlation
- Detection engineering
- Alert triage
- Incident response
- Threat intelligence
- Indicators of compromise
- Endpoint security
- Network monitoring
- Security automation
- Security playbooks
- Incident documentation
- Recovery and lessons learned

### DOMAIN 18 — AI AND MACHINE LEARNING SECURITY

Include:
- Machine learning fundamentals
- Neural networks
- LLM architecture
- Embeddings
- Vector databases
- RAG
- AI agents
- Model security
- Data poisoning concepts
- Adversarial machine learning concepts
- Prompt injection
- Indirect prompt injection
- Insecure output handling
- AI data leakage
- Model supply chain
- AI system threat modeling
- LLM application security
- Secure agent architecture
- AI security testing
- AI governance

### DOMAIN 19 — SOFTWARE AND SUPPLY CHAIN SECURITY

Include:
- Secure SDLC
- Code review
- Dependency security
- Package management security
- SBOM
- CI/CD security
- Secrets management
- Build security
- Code signing
- Software provenance
- Static application security testing
- Dynamic application security testing concepts
- Infrastructure security testing
- Security testing automation

### DOMAIN 20 — PROFESSIONAL SECURITY ENGINEERING

Include:
- Security architecture
- Security requirements
- Risk analysis
- Technical writing
- Research methodology
- Security reports
- Documentation
- Communication
- Responsible disclosure
- Security project management
- Building security tools
- Testing security tools
- Maintaining security tools
- Professional ethics
- Career development
- Portfolio projects

## 7. LESSON CONTENT REQUIREMENTS

Every lesson must follow a consistent structure.

Required fields:

1. Lesson title
2. Domain
3. Learning path
4. Difficulty
5. Estimated duration
6. Prerequisites
7. Learning objectives
8. Introduction
9. Core theory
10. Technical explanations
11. Important terminology
12. Architecture diagrams or illustrations where appropriate
13. Realistic examples
14. Code examples where appropriate
15. Common misconceptions
16. Security implications
17. Practical demonstration
18. Interactive exercise
19. Knowledge check
20. Challenge
21. Detailed explanation of the solution
22. Summary
23. Further reading
24. References and source dates
25. Next recommended lesson

Lessons must teach the subject, not merely list definitions.

Use progressively deeper explanations:
- Beginner: What is it?
- Intermediate: How does it work?
- Advanced: Why is it designed this way?
- Expert-oriented: What are the limitations, trade-offs and research questions?

For code:
- Explain the code.
- Identify dependencies.
- Include expected output.
- Include safe test conditions.
- Explain common errors.
- Include tests where appropriate.

Never invent technical references or citations.

## 8. ADAPTIVE LEARNING ENGINE

Implement a deterministic learning engine.

Track:
- Lesson completion
- Assessment accuracy
- Exercise success
- Hints used
- Attempts
- Reasoning quality when assessed
- Review history
- Time since last review

Build:
- Topic mastery
- Skill dependencies
- Knowledge gap detection
- Spaced revision
- Adaptive difficulty
- Recommended next lesson
- Personalized practice

The engine must explain why it recommends a particular topic.

Do not let an AI model arbitrarily change learner progress or mastery values.

## 9. RPG SYSTEM

Implement:

- Operator profile
- XP
- Levels
- Skill points
- Skill tree
- Unlockable areas
- Mission progression
- Achievements
- Daily missions
- Weekly challenges
- Boss investigations
- Collectible badges
- Facility customization
- Learning streaks
- Progress history

Rewards should reflect actual learning.

Avoid punishing the learner for taking breaks.

## 10. MISSION AND CTF SYSTEM

Create fictional, self-contained missions.

Each mission should have:
- Briefing
- Scenario
- Background
- Objectives
- Available evidence
- Difficulty
- Hints
- Tasks
- Answer validation
- Explanation
- XP reward
- Related skills

Examples:
- DNS Clue Hunt
- Header Detective
- Packet Trail
- Linux Permission Investigation
- Log File Mystery
- Certificate Inspector
- Binary Breadcrumbs
- Authentication Design Review
- AI Prompt Injection Defense
- Cloud Configuration Audit

The mission engine must support adding new missions through structured content files.

## 11. SAFE PRACTICAL ENVIRONMENTS

Implement two distinct modes.

SIMULATION MODE:
- Browser-based simulated terminal.
- Fictional network topology.
- Sample HTTP requests and responses.
- Fictional DNS records.
- Sample logs.
- Synthetic packet data.
- Simulated Linux filesystems.
- Educational vulnerability demonstrations.
- Deterministic exercise results.

LOCAL LAB MODE:
- Intentionally designed local learning environments.
- Explicit authorization and scope.
- Isolation from the host and external networks.
- Resource limits.
- Safe sample applications.
- Reset functionality.
- No public vulnerable services.

Never execute arbitrary learner commands on the host operating system.

Never expose intentionally vulnerable labs publicly.

Never include unauthorized access, credential theft, stealth, persistence, destructive payloads or evasion instructions.

## 12. LOCAL AI MENTOR

Integrate Ollama.

The mentor must have four modes:

TEACHER:
Explain concepts and answer questions.

INVESTIGATOR:
Help reason through fictional investigations.

COACH:
Provide progressive hints without immediately revealing solutions.

REVIEWER:
Evaluate submitted work and explain errors.

Requirements:
- Local-only inference.
- Configurable model.
- Connection status.
- Graceful error handling.
- Context retrieval from Markdown lessons.
- Relevant personal notes when requested.
- Conversation history.
- Context limits.
- Optional model unloading.
- AI-disabled fallback.

The AI must not fabricate lesson content or claim a learner has mastered a skill without assessment evidence.

## 13. KNOWLEDGE VAULT

Implement:
- Personal notes
- Markdown documents
- Search
- Tags
- Bookmarks
- Glossary
- Research journal
- Lesson links
- Revision history
- Export and backup

## 14. WORKSHOP TOOLS

Build safe educational tools:

- SHA-256 file hashing in the browser
- HTTP header inspector for supplied data
- DNS record interpretation
- IPv4 subnet calculator
- Log file analyzer for sample logs
- JSON formatter and validator
- Base64 encoding and decoding
- Cryptographic demonstrations
- Certificate information viewer for supplied certificates
- Packet structure viewer for sample packet data
- Security report generator
- Python learning project templates

Each tool must have explanations and sample data.

## 15. USER INTERFACE AND VISUAL DESIGN

Visual identity:
- Futuristic underground cybersecurity facility.
- Dark charcoal and black backgrounds.
- Purple and violet accent lighting.
- Subtle blue highlights.
- Holographic elements.
- High-quality typography.
- Clean readable layouts.
- Responsive design.
- Minimal animation.
- Low resource usage.

The UI should combine:
- RPG exploration
- Professional technical dashboard
- Cybersecurity laboratory
- Interactive academy

Do not sacrifice readability for visual effects.

Avoid excessive animations and heavy 3D rendering.

## 16. DATABASE DESIGN

Create proper persistent data structures for:

- User profile
- Skills
- Skill prerequisites
- Domains
- Learning paths
- Modules
- Lessons
- Exercises
- Assessments
- Assessment attempts
- Missions
- Mission attempts
- XP transactions
- Achievements
- Notes
- Bookmarks
- AI conversations
- Review schedules
- Application settings

Use migrations or a reliable schema upgrade strategy.

Provide database backup and restore.

## 17. PERFORMANCE AND RELIABILITY

Targets:
- Lightweight idle resource consumption.
- Fast application startup.
- No unnecessary AI calls.
- No unnecessary polling.
- Lazy loading for large curriculum sections.
- Database indexing where useful.
- Graceful handling of Ollama outages.
- Automatic service restart.
- Persistent progress.
- Clear logs.
- Backup support.

## 18. SECURITY AND PRIVACY

- Bind to localhost by default.
- Require authentication for private LAN access.
- Do not expose Ollama directly.
- Protect API endpoints.
- Validate all inputs.
- Restrict file access to approved directories.
- Avoid arbitrary shell execution.
- Do not store secrets in source code.
- Keep logs free of sensitive data.
- Use HTTPS if accessed remotely.
- Keep vulnerable training environments isolated.

## 19. TESTING AND QUALITY ASSURANCE

Test:
- Frontend navigation
- Backend endpoints
- Database persistence
- Progress tracking
- XP calculations
- Skill unlocking
- Adaptive recommendations
- Lesson rendering
- Exercise validation
- Mission completion
- AI connectivity
- AI failure handling
- Search
- Notes
- Backup and restore
- Responsive layout
- Security boundaries
- Application startup and restart

No feature should be marked complete merely because its button exists.

## 20. DEVELOPMENT WORKFLOW

Before changing existing files:

1. Inspect the existing project.
2. Identify the current architecture.
3. Inventory all files.
4. Identify incomplete features.
5. Produce an implementation plan.
6. Identify risks and dependencies.
7. Avoid unnecessary rewrites.

Implement in controlled phases.

After each phase:
- Run tests.
- Check logs.
- Verify the feature manually.
- Update documentation.
- Record known limitations.

Do not overwrite user data.

Do not delete existing working functionality without approval.

## 21. DEFINITION OF DONE

CyberForge is complete only when:

- The application starts successfully.
- The dashboard works.
- Curriculum navigation works.
- Lessons contain actual educational content.
- Progress persists after restart.
- Skill tracking works.
- Adaptive recommendations work.
- XP and achievements work.
- Missions can be completed and validated.
- The AI mentor communicates with local Ollama.
- AI failure does not break the academy.
- Workshop tools work.
- Knowledge Vault works.
- Backups can be restored.
- The application runs on the specified ZenBook.
- Private access is properly configured.
- Automated tests pass.
- Documentation explains installation, usage and maintenance.

Do not claim completion for features that are only mocked or visually represented.

## FINAL INSTRUCTION

Prioritize a complete, reliable and educationally meaningful application over a large collection of unfinished features.

Build CyberForge as a modular platform so that new cybersecurity disciplines, lessons, missions, tools and AI capabilities can be added indefinitely.

The final deliverable must include:
1. Working application.
2. Complete source code.
3. Database initialization and migrations.
4. Actual curriculum content.
5. Mission and exercise content.
6. Ollama integration.
7. Automated tests.
8. Installation instructions.
9. Deployment instructions.
10. Backup and recovery instructions.
11. Architecture documentation.
12. Feature completion report.

Begin by inspecting the existing project and producing a detailed implementation plan. Do not start destructive changes before explaining the plan.