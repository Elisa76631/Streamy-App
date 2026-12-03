# Streamy – Desktop Streaming Catalog
 
*   **Student:** Elisa Bourrel
*   **Neptun Code:** BU8FQ5
*   **Course:** Software Technology (GEIAL314-B2a) – University of Miskolc
---
 
## About the Project
 
Streamy is a desktop application, written in Python, that lets a viewer sign in, browse a catalog of
films and TV shows, read and write reviews, and watch trailers. It is the implementation of the
**Streamy video streaming platform** modeled during the Software Technology course: the requirements,
UML class diagram, database schema and sequence diagrams produced in the labs are turned here into
working code.
 
The application runs **fully offline**: no web browser, no server. All data is stored locally in a
SQLite database.
 
## Features
 
| Feature | Description |
|---------|-------------|
| Viewer login | Username / password authentication with hashed passwords (SHA-256) |
| Catalog | Films and TV shows displayed as posters, Disney+-style dark interface |
| Filters & search | Home / Films / TV Shows tabs and live search by title |
| Title details | Year, genre, duration or seasons/episodes, average rating |
| Reviews | Rate a title from 1 to 5 stars and post a comment |
| Title management | Add a film or TV show in a pop-up form, delete with confirmation |
| Trailers | ▶ Play opens the trailer in the computer's default video player |
| Persistence | Every change is saved in `streamy.db` and kept between sessions |
 
Demo account: **`viewer`** / **`streamy123`**
 
## Technologies
 
| Technology | Role |
|------------|------|
| Python 3.10+ | Programming language |
| Tkinter | Desktop graphical interface (included with Python) |
| SQLite | Local relational database (included with Python) |
| Pillow | Loading and resizing poster images |
| PyInstaller | Packaging into a standalone `Streamy.exe` |
| Mermaid | Architecture diagrams written as code |
 
## Architecture
 
The application is split into layers: the interface never talks to the database directly, it goes
through the persistence layer, which converts table rows into domain objects.
 
```mermaid
---
title: Streamy Desktop Application Architecture
---
flowchart TD
    Viewer["👤 Viewer <br> (Mouse / Keyboard)"]
    UI["🖥️ Tkinter Interface <br> (login.py, catalog.py, dialogs.py)"]
    Models["⚙️ Domain Models <br> (models.py)"]
    DB["📦 Persistence Layer <br> (database.py)"]
    Storage[("💾 SQLite Database <br> (streamy.db)")]
    Player{"🎬 Video Player <br> (Operating System)"}
 
    Viewer -- Clicks and typing --> UI
    UI -- Reads and saves data --> DB
    DB -- Builds objects --> Models
    DB -- SQL queries --> Storage
    UI -- Play trailer --> Player
```
 
Detailed design documents:
 
- [Software Requirements Specification](docs/SRS.md) – functional and non-functional requirements, C4 context diagram
- [Architecture](docs/architecture.md) – C4 component diagram, UML class diagram, ERD, login sequence diagram, add-title flowchart
## Getting Started
 
### Prerequisites
 
- Python 3.10 or newer
- Git
### Installation
 
```bash
git clone https://github.com/Elisa76631/Streamy-App.git
cd Streamy-App
pip install pillow
```
 
### Run the application
 
```bash
python main.py
```
 
The database `streamy.db` is created automatically on first launch, with 10 demo titles and the demo account.
 
Optional media:
 
- put poster pictures in the `posters/` folder (e.g. `posters/inception.jpg`);
- put a video named `trailer.mp4` in the `videos/` folder to test the Play button.
Titles without a picture are shown with a color gradient.
 
## Build the Executable
 
```bash
pip install pyinstaller
pyinstaller --onefile --windowed --name Streamy main.py
```
 
`Streamy.exe` is created in the `dist/` folder. Copy the `posters/` and `videos/` folders next to it,
then double-click to launch.
 
## Project Structure
 
```
Streamy-App/
├── docs/
│   ├── SRS.md            # Requirements specification
│   └── architecture.md   # Diagrams (C4, UML, ERD, sequence)
├── posters/              # Poster pictures
├── videos/               # Trailer videos
├── main.py               # Entry point and menu bar
├── login.py              # Login window
├── catalog.py            # Main catalog window
├── dialogs.py            # Add-title pop-up
├── models.py             # Domain classes (Title, Film, TVShow, Season, Episode, Review, User)
├── database.py           # SQLite persistence layer
├── posters.py            # Poster image loading
└── theme.py              # Colors, fonts and drawing helpers
```
 
## Development Workflow
 
The project was developed with the workflow practiced in the labs:
 
- **Kanban board** (GitHub Projects) with one issue per feature, moved from *Todo* to *In Progress* to *Done*;
- **Feature branches** (`feature/...`) created from `main` for every issue;
- **Pull Requests** with a validation checklist, linked to their issue with `Closes #X` and merged into `main`;
- **Conventional commit messages** (`feat:`, `fix:`, `docs:`, `build:`).
 