"""Streamy domain models (UML class diagram from Labs 7-8)."""

class Review:

    """A viewer's opinion about a title (rating from 1 to 5 stars)."""

class Review:
    """A viewer's opinion about a title (rating from 1 to 5 stars)."""

    def __init__(self, rating, text, author="viewer", review_id=None):

        if not 1 <= rating <= 5:
            raise ValueError("Rating must be between 1 and 5")
        self.review_id = review_id
        self.rating = rating
        self.text = text
        self.author = author

    def stars(self):

        return "★" * self.rating + "☆" * (5 - self.rating)

class Title:


    """Base class for every media asset of the catalog (generalization)."""

    kind = "title"

    def __init__(self, name, release_year, genre, trailer="", title_id=None):

        self.title_id = title_id
        self.name = name
        self.release_year = release_year
        self.genre = genre
        self.trailer = trailer  # path to a video file 
        self.poster = ""   # path to a poster image
        self.reviews = []       # Title 1 -- 0..* Review

    def add_review(self, review):

        self.reviews.append(review)

    def average_rating(self):

        if not self.reviews:

            return 0
        
        return round(sum(r.rating for r in self.reviews) / len(self.reviews), 
1)
    def summary(self):

        return f"{self.kind.upper()}  •  {self.release_year}  •  {self.genre.upper()}"

class Film(Title):

    """A single movie (inherits from Title)."""

    kind = "film"
    
    def __init__(self, name, release_year, genre, duration_minutes=0, trailer="", title_id=None):

        super().__init__(name, release_year, genre, trailer, title_id)
        self.duration_minutes = duration_minutes

    def summary(self):

        return super().summary() + f"  •  {self.duration_minutes} MIN"
    
class Episode:

    """An episode only exists inside a Season (composition)."""

    def __init__(self, number, title, duration_minutes):

        self.number = number
        self.title = title

        self.duration_minutes = duration_minutes

class Season:

    """A season only exists inside a TVShow (composition) and owns 1..* episodes."""

    def __init__(self, number):

        self.number = number
        self.episodes = []

    def add_episode(self, title, duration_minutes):

        episode = Episode(len(self.episodes) + 1, title, duration_minutes)
        self.episodes.append(episode)
        return episode
    
class TVShow(Title):

    """A series made of seasons (inherits from Title)."""

    kind = "tv show"

    def __init__(self, name, release_year, genre, trailer="", title_id=None):

        super().__init__(name, release_year, genre, trailer, title_id)
        self.seasons = []  # TVShow 1 *-- 1..* Season
    
    def add_season(self):

        season = Season(len(self.seasons) + 1)
        self.seasons.append(season)
        return season
    
    def episode_count(self):

        return sum(len(s.episodes) for s in self.seasons)
    
    def summary(self):

        n = len(self.seasons)
        return super().summary() + f"  •  {n} SEASON{'S' if n != 1 else ''}"

class User:

    """A Streamy viewer account."""

    def __init__(self, username, user_id=None):

        self.user_id = user_id
        self.username = username


if __name__ == "__main__":
# Quick self-test
    film = Film("Inception", 2010, "Sci-Fi", 148)
    film.add_review(Review(5, "Amazing"))
    film.add_review(Review(4, "Great"))
    show = TVShow("Dark", 2017, "Mystery")
    s1 = show.add_season()
    s1.add_episode("Secrets", 51)
    s1.add_episode("Lies", 44)
    print(film.name, "-", film.summary(), "- average:", 
    film.average_rating())
    print(show.name, "-", show.summary(), "-", show.episode_count(), 
    "episodes")