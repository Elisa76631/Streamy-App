# Streamy Desktop App – Software Requirements Specification (SRS)
## 1. Purpose
Streamy is a desktop application that lets a viewer browse a catalog of films 
and TV shows, manage titles, write reviews and watch trailers. 
## 2. Scope
**In scope:** viewer login, catalog browsing, search and filters, 
adding/deleting titles, reviews, trailer playback.
**Out of scope:** real video streaming over the internet, payments, multiple 
user profiles, recommendations.
## 3. Functional Requirements (FR)
| ID | Requirement |
|----|-------------|
| FR-01 | The system shall authenticate a viewer with a username and password. |
| FR-02 | The system shall display an error message when the credentials are invalid. |
| FR-03 | The system shall display the catalog of films and TV shows as posters with a picture for each title. |
| FR-04 | The system shall filter the catalog by type (Home, Films, TV Shows). |
| FR-05 | The system shall search titles by name. |
| FR-06 | The system shall show the details of a selected title (year, genre, duration or seasons, average rating). |
| FR-07 | The system shall let the viewer add a new film or TV show. |
| FR-08 | The system shall let the viewer delete a title after confirmation. |
| FR-09 | The system shall let the viewer post a review with a rating from 1 to 5 stars. |
| FR-10 | The system shall open the trailer of a title in the computer's video player. |
## 4. Non-Functional Requirements (NFR)
| ID | Requirement |
|----|-------------|
| NFR-01 | The application shall be written in Python 3 with Tkinter, SQLite and Pillow (poster images). |
| NFR-02 | The application shall run offline as a desktop application (no web browser, no server). |
| NFR-03 | Data shall persist locally in a SQLite database file 
(`streamy.db`). |
| NFR-04 | Passwords shall never be stored in plain text (SHA-256 hash). |
| NFR-05 | The catalog shall load in less than 2 seconds for 100 titles. |
| NFR-06 | The application shall be distributable as a standalone executable 
(`Streamy.exe`). |
## 5. System Context (C4 Level 1)
```mermaid
flowchart TB
    classDef person fill:#08427b,stroke:#052e56,color:#ffffff
    classDef system fill:#1168bd,stroke:#0b4884,color:#ffffff
    classDef external fill:#666666,stroke:#0b4884,color:#ffffff
    Viewer["Viewer<br/>[Person]<br/><br/>Browses titles, writes 
reviews<br/>and watches trailers"]
    Streamy["Streamy Desktop App<br/>[Software System]<br/><br/>Manages the 
catalog,<br/>reviews and viewer login"]
    Player["Video Player<br/>[External System]<br/><br/>Default media 
player<br/>of the operating system"]
    FS["File System<br/>[External System]<br/><br/>Stores streamy.db<br/>and 
trailer videos"]
    Viewer -- "Uses<br/>[Mouse / Keyboard]" --> Streamy
    Streamy -- "Opens trailers with" --> Player
    Streamy -- "Reads / writes" --> FS
    class Viewer person
    class Streamy system
    class Player,FS external
```