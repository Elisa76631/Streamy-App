# Streamy – Desktop App
Streamy is a desktop application (Python, Tkinter, SQLite) to browse a catalog of films and TV shows,
write reviews and watch trailers. Software Technology project – GEIAL314-B2a.
## Features- Viewer login (demo account: `viewer` / `streamy123`)- Disney+-style catalog with posters, filters (Home / Films / TV Shows) and 
search- Title details: average rating, seasons and episodes- Add a film or TV show, delete a title- Reviews rated from 1 to 5 stars- ▶ Play button that opens the trailer in the computer's video player
## Run from source
```bash
python main.py
```
Requires Python 3.10+ (Tkinter and SQLite are included) and Pillow (`pip install pillow`). Put a video named `trailer.mp4` in the `videos` folder to test the Play button, and the poster pictures in the `posters` folder.
## Build the executable
Page 54 of 57
Streamy App – Project Guide
```bash
pip install pyinstaller
pyinstaller --onefile --windowed --name Streamy main.py
```
The executable is created in `dist/`. Copy the `videos` and `posters` folders next to `Streamy.exe`.
## Documentation- [Software Requirements Specification](docs/SRS.md)- [Architecture diagrams](docs/architecture.md)
## Project structure
| File | Role |
|------|------|
| `main.py` | Entry point, menu bar |
| `login.py` | Login window |
| `catalog.py` | Main catalog window |
| `dialogs.py` | Add-title pop-up |
| `models.py` | Domain classes |
| `database.py` | SQLite persistence layer |
| `theme.py` | Colors, fonts, drawing helpers |
| `posters.py` | Poster image loading (Pillow) |