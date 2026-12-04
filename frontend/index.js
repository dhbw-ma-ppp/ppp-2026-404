async function showSearchResults() {

    const heading = document.querySelector("#results-heading");
    const message = document.querySelector("#search-message");
    const resultsList = document.querySelector("#search-results");

    const params = new URLSearchParams(window.location.search);
    const searchTerm = (params.get("title") || "").trim();

    if (searchTerm === "") {
        message.textContent = "Enter a movie title on the home page to start a search.";
        return;
    }

    heading.textContent = `Search results for “${searchTerm}”`;
    message.textContent = "Searching for movies...";

    try {
        const url = `/movie/search/${encodeURIComponent(searchTerm)}`;
        const response = await fetch(url);

        if (!response.ok) {
            throw new Error(`Movie search failed (HTTP ${response.status}).`);
        }

        const movies = await response.json();

        if (!Array.isArray(movies)) {
            throw new Error("The search endpoint did not return a movie list.");
        }

        // Eine leere Liste ist eine erfolgreiche Suche mit null Treffern.
        if (movies.length === 0) {
            message.textContent = "No movies found.";
            return;
        }

        for (const movie of movies) {
            const item = document.createElement("li");
            // dataset.movieId erzeugt am <li> das HTML-Attribut data-movie-id.
            // Damit kannst du den Film später beim Bewerten wiedererkennen.
            item.dataset.movieId = movie.movieId;
            const title = document.createElement("span");
            title.className = "movie-title";
            title.textContent = movie.title;
            // load_movies() trennt das Erscheinungsjahr bereits vom Titel.
            // Nur wenn ein Jahr vorhanden ist, hängen wir es in Klammern an.
            if (movie.year != null) {
                title.textContent += ` (${movie.year})`;
            }
            item.appendChild(title);

            // genres ist eine Liste. Aus ["Action", "Drama"] wird "Action, Drama".
            if (movie.genres.length > 0) {
                const genres = document.createElement("span");
                genres.textContent = movie.genres.join(", ");
                item.appendChild(genres);
            }

            const rating = document.createElement("span");
            rating.className = "movie-rating";

            if (movie.count === 0) {
                rating.textContent = " · Not yet rated (0 ratings)";
            } else {
                const label = movie.count === 1 ? "rating" : "ratings";
                rating.textContent = ` · Rating: ${movie.average_rating} (${movie.count} ${label})`;
            }

            item.appendChild(rating);

            // Der fertige Eintrag kommt in <ul id="search-results">.
            resultsList.appendChild(item);
        }

        if (movies.length === 1) {
            message.textContent = "1 movie found.";
        } else {
            message.textContent = `${movies.length} movies found.`;
        }
    } catch (error) {
        // Auf der Seite steht eine kurze Meldung. Die Fehlerursache steht
        // in der Browserkonsole, beispielsweise ein HTTP-Fehler der API.
        message.textContent = "Could not load the search results. Please try again.";
        console.error(error);
    }
}

// Durch defer in suche.html sind Überschrift, Meldung und Liste jetzt verfügbar.
showSearchResults();