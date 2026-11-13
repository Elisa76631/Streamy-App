# Streamy Desktop Application

## Software Technology Course Project
*   **Student Identity:** Bourrel Elisa
*   **Neptun System Code:** BU8FQ5
*   **Course Section Reference:** GEIAL314-B2a

---

## Project Overview
Streamy is a **desktop application** built with Python that turns the Streamy architecture
designed in Labs 1–9 into working software: viewer login, a catalog of films and TV shows,
reviews and trailer playback. It runs offline on the computer, without a web browser or a server.

## Application Architecture
The diagram below maps out how the viewer's actions travel through the application layers
down to the local database, using a **Diagrams-as-Code** design pipeline.

```mermaid
---
title: Streamy Desktop Application Architecture
---
flowchart TD
    %% Application layers from the viewer down to local storage

    Viewer["👤 Viewer <br> (Mouse / Keyboard)"]
    UI["🖥️ Tkinter Interface <br> (Login, Catalog, Dialogs)"]
    Logic["⚙️ Domain Models <br> (Title, Film, TVShow, Review)"]
    Persistence["📦 Persistence Layer <br> (database.py)"]
    Storage[("💾 SQLite Database <br> (streamy.db)")]
    Player{"🎬 Video Player <br> (Operating System)"}

    Viewer -- 1. Clicks and typing --> UI
    UI -- 2. Business rules --> Logic
    Logic -- 3. SQL queries --> Persistence
    Persistence -- 4. Read / write --> Storage
    UI -- 5. Play trailer --> Player
```