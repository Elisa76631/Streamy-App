# Streamy Desktop App – Architecture
## 1. Component Diagram (C4 Level 3)
```mermaid
---
title: "Streamy Desktop App: Component Diagram"
---
flowchart TD
    classDef person fill:#08427b,stroke:#052e56,color:#ffffff
    classDef component fill:#85bbf0,stroke:#5d82a8,color:#000000
    classDef external fill:#666666,stroke:#0b4884,color:#ffffff
    Viewer["Viewer<br/>[Person]"]
    subgraph app [Streamy Desktop Application]
        Main["main.py<br/>[Entry point]<br/><br/>Starts the app and menus"]
        Login["login.py<br/>[Tkinter Window]<br/><br/>Authenticates the viewer"]
        Catalog["catalog.py<br/>[Tkinter Window]<br/><br/>Posters, details, reviews"]
        Dialogs["dialogs.py<br/>[Tkinter Dialog]<br/><br/>Adds a new title"]
        Models["models.py<br/>[Domain classes]<br/><br/>Title, Film, TVShow, Review"]
        DB["database.py<br/>[Persistence layer]<br/><br/>SQL queries and mapping"]
        Posters["posters.py<br/>[Pillow module]<br/><br/>Poster images"]
        Theme["theme.py<br/>[Style module]<br/><br/>Colors, fonts, styles"]
        Catalog --> Posters
        Login -.-> Theme
        Catalog -.-> Theme
        Main --> Login
        Main --> Catalog
        Catalog --> Dialogs
        Login --> DB
        Catalog --> DB
        Dialogs --> DB
        DB --> Models
    end
    SQLite[("streamy.db<br/>[SQLite]")]
    Player["Video Player<br/>[External System]"]
    Viewer -- "Clicks / types" --> Main
    DB -- "SQL" --> SQLite
    Catalog -- "Opens trailer" --> Player

    class Viewer person
    class Main,Login,Catalog,Dialogs,Models,DB,Posters,Theme component
    class SQLite,Player external
    style app fill:none,stroke:#CCC,stroke-width:2px,stroke-dasharray:5 5
```
## 2. Class Diagram (Labs 7–8)
```mermaid
classDiagram
    direction TB
    class Title {
        +int title_id
        +str name
        +int release_year
        +str genre
        +str trailer
        +str poster
        +add_review(review)
        +average_rating() float
        +summary() str
    }
    class Film {
        +int duration_minutes
        +summary() str
    }
    class TVShow {
        +add_season() Season
        +episode_count() int
        +summary() str
    }
    class Season {
        +int number
        +add_episode(title, duration) Episode
    }
    class Episode {
        +int number
        +str title
        +int duration_minutes
    }
    class Review {
        +int review_id
        +int rating
        +str text
        +str author
        +stars() str
    }

    class User {
        +int user_id
        +str username
    }
    Title <|-- Film
    Title <|-- TVShow
    TVShow "1" *-- "0..*" Season : contains
    Season "1" *-- "1..*" Episode : contains
    Title "1" o-- "0..*" Review : collects
    User "1" -- "0..*" Review : writes
```
## 3. Entity-Relationship Diagram (Lab 9)
```mermaid
erDiagram
    USERS {
        int user_id PK
        string username
        string password_hash
    }
    TITLES {
        int title_id PK
        string name
        string kind
        int release_year
        int duration_minutes
        string trailer
        string poster
    }
    SEASONS {
        int season_id PK
        int title_id FK
        int season_number
    }
    EPISODES {
        int episode_id PK
        int season_id FK
        string episode_title
        int duration_minutes
    }
    REVIEWS {
        int review_id PK
        int title_id FK
        string author
        int rating_stars

        string review_text
    }
    GENRES {
        int genre_id PK
        string genre_name
    }
    TITLE_GENRES {
        int title_id FK
        int genre_id FK
    }
    TITLES ||--o{ SEASONS : hosts
    SEASONS ||--|{ EPISODES : hosts
    TITLES ||--o{ REVIEWS : collects
    USERS ||--o{ REVIEWS : writes
    TITLES ||--o{ TITLE_GENRES : categorizes
    GENRES ||--o{ TITLE_GENRES : classifies
```
## 4. Login Sequence Diagram (Lab 6)
```mermaid
sequenceDiagram
    actor Viewer
    participant Login as LoginWindow
    participant DB as database.py
    participant SQLite as streamy.db
    Viewer->>Login: Enter username and password
    Viewer->>Login: Click SIGN IN
    Login->>DB: check_login(username, password)
    activate DB
    DB->>DB: hash_password(password)
    DB->>SQLite: SELECT password_hash FROM users
    SQLite-->>DB: stored hash
    DB-->>Login: True / False
    deactivate DB
    alt Valid credentials
        Login->>Login: Close login window
        Login-->>Viewer: Show catalog window
    else Invalid credentials
        Login-->>Viewer: "Invalid username or password."
    end
```
## 5. Add-Title Flowchart (Lab 6 Extra)

Streamy App – Project Guide
```mermaid
flowchart TD
Start([Viewer clicks + ADD TITLE]) --> Fill[Fill in the form]
Fill --> Save{Click SAVE}
Save --> CheckName{Title empty?}
CheckName -- Yes --> ErrName[Show 'Missing title'] --> Fill
CheckName -- No --> CheckYear{Valid year?}
CheckYear -- No --> ErrYear[Show 'Invalid year'] --> Fill
CheckYear -- Yes --> Insert[database.add_title]
Insert --> Refresh[Refresh catalog and select new title]
Refresh --> End([Done])
```
## 6. Account Creation Flowchart (Lab 6 Extra)
```mermaid
flowchart TD
    Start([Viewer clicks Create an account]) --> Fill[Fill username, password, confirmation]
    Fill --> Submit{Click CREATE ACCOUNT}
    Submit --> U{Username valid?<br/>3-20 letters, digits or _}
    U -- No --> E1[Show error] --> Fill
    U -- Yes --> P{Password valid?<br/>6+ chars with a digit}
    P -- No --> E2[Show error] --> Fill
    P -- Yes --> C{Passwords match?}
    C -- No --> E3[Show error] --> Fill
    C -- Yes --> T{Username free?}
    T -- No --> E4[Show 'already taken'] --> Fill
    T -- Yes --> Save[create_user: store SHA-256 hash]
    Save --> Back([Back to sign-in, username pre-filled])
```
## 7. Development Workflow (Labs 1–3 and 5)
```mermaid
flowchart TB
    I[Issue in Todo] --> P[Move to In Progress]
    P --> B[git checkout -b feature/...]
    B --> C[Code and test locally]
    C --> CM[git add / commit / push]
    CM --> PR[Pull Request<br/>checklist + Closes #X]
    PR --> M[Merge into main<br/>delete branch]
    M --> D[Issue moves to Done]
    M --> S[git checkout main<br/>git pull]
```