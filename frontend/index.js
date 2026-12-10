const usernameInput = document.querySelector("#username");
const searchMessage = document.querySelector("#search-message");
const resultsList = document.querySelector("#search-results");
const recommendationMessage = document.querySelector("#recommendation-message");
const recommendationList = document.querySelector("#recommendation-list");

let recommendationRequest = 0;
let savingRating = false;

function movieTitle(movie) {
    return movie.year == null ? movie.title : `${movie.title} (${movie.year})`;
}

function rememberMovie(movie) {
    const { movieId, title, year } = movie;
    const movies = JSON.parse(localStorage.getItem("selectedMovies") || "[]");
    const others = movies.filter(saved => saved.movieId !== movieId);
    localStorage.setItem("selectedMovies", JSON.stringify([{ movieId, title, year }, ...others]));
}

async function rateMovie(movie, select, button, message) {
    const username = usernameInput.value.trim();
    if (!username) {
        message.textContent = "Enter your username to save this rating.";
        usernameInput.focus();
        return;
    }

    if (savingRating) {
        message.textContent = "Wait for the current rating to finish saving.";
        return;
    }

    const rating = select.value;
    const params = new URLSearchParams({ movie_id: movie.movieId, rating });
    savingRating = true;
    select.disabled = true;
    button.disabled = true;
    message.textContent = "Saving rating…";

    try {
        const response = await fetch(
            `/user/${encodeURIComponent(username)}/rating?${params}`,
            { method: "POST" }
        );

        if (!response.ok) {
            const error = await response.json().catch(() => null);
            message.textContent = typeof error?.detail === "string"
                ? error.detail
                : "Could not save your rating. Try again.";
            return;
        }

        message.textContent = `Saved ${rating}/5 for ${username}.`;
        rememberMovie(movie);

        if (usernameInput.value.trim() === username) {
            showRecommendations();
        }
    } catch (error) {
        message.textContent = "Could not save your rating. Try again.";
        console.error(error);
    } finally {
        savingRating = false;
        select.disabled = false;
        button.disabled = false;
    }
}

function createRatingRow(movie) {
    const item = document.createElement("li");
    const title = document.createElement("span");
    title.className = "movie-title";
    title.textContent = movieTitle(movie);
    item.append(title);

    const details = [];
    if (movie.genres?.length) {
        details.push(movie.genres.join(", "));
    }
    if (movie.count === 0) {
        details.push("No community ratings yet");
    } else if (movie.average_rating != null) {
        details.push(`★ ${movie.average_rating}/5 (${movie.count} ratings)`);
    }
    if (details.length) {
        const metadata = document.createElement("span");
        metadata.className = "movie-details";
        metadata.textContent = details.join(" · ");
        item.append(metadata);
    }

    const form = document.createElement("form");
    form.className = "rating-form";

    const select = document.createElement("select");
    select.required = true;
    select.setAttribute("aria-label", `Your rating for ${title.textContent}`);
    select.add(new Option("Choose rating", ""));
    for (let rating = 0.5; rating <= 5; rating += 0.5) {
        select.add(new Option(`${rating} ${rating === 1 ? "star" : "stars"}`, rating));
    }

    const button = document.createElement("button");
    button.textContent = "Save rating";
    button.type = "submit";

    const message = document.createElement("p");
    message.className = "rating-message";
    message.setAttribute("role", "status");

    form.addEventListener("submit", event => {
        event.preventDefault();
        rateMovie(movie, select, button, message);
    });

    form.append(select, button);
    item.append(form, message, createSimilarMovies(movie, title.textContent));
    return item;
}

function createSimilarMovies(movie, label) {
    const container = document.createElement("div");
    container.className = "similar-movies";

    const toggle = document.createElement("button");
    toggle.type = "button";
    toggle.className = "secondary-button";
    toggle.textContent = "People who liked this also liked";
    toggle.setAttribute("aria-expanded", "false");

    const panel = document.createElement("div");
    panel.className = "similar-panel";
    panel.hidden = true;
    panel.id = `similar-${movie.movieId}-${crypto.randomUUID()}`;
    panel.setAttribute("aria-label", `Movies similar to ${label}`);
    toggle.setAttribute("aria-controls", panel.id);

    let loaded = false;
    toggle.addEventListener("click", async () => {
        const open = toggle.getAttribute("aria-expanded") !== "true";
        toggle.setAttribute("aria-expanded", String(open));
        panel.hidden = !open;
        if (open && !loaded) {
            loaded = await loadSimilarMovies(movie.movieId, panel);
        }
    });

    container.append(toggle, panel);
    return container;
}

async function loadSimilarMovies(movieId, panel) {
    const message = document.createElement("p");
    message.className = "similar-message";
    message.setAttribute("role", "status");
    message.textContent = "Loading similar movies…";
    panel.replaceChildren(message);

    try {
        const response = await fetch(`/movie/similar/${encodeURIComponent(movieId)}?n=10`);
        if (response.status === 404) {
            message.textContent = "This movie is not in the dataset.";
            return true;
        }
        if (!response.ok) {
            throw new Error(`HTTP ${response.status}`);
        }

        const movies = await response.json();
        if (!movies.length) {
            message.textContent = "No similar movies found.";
            return true;
        }

        // the backend says how the result was found: "ratings" or a fallback
        // (genres and year) for movies with only a few ratings
        const basedOn = movies[0].based_on;
        message.textContent = basedOn === "ratings"
            ? "Rated alike by the same people:"
            : `Based on ${basedOn}.`;

        const list = document.createElement("ul");
        list.className = "similar-list";
        for (const similar of movies) {
            const item = document.createElement("li");
            item.textContent = movieTitle(similar);
            if (similar.ratings != null) {
                const count = document.createElement("span");
                count.className = "movie-details";
                count.textContent = ` · ${similar.ratings} ratings`;
                item.append(count);
            }
            list.append(item);
        }
        panel.append(list);
        return true;
    } catch (error) {
        message.textContent = "Could not load similar movies. Try again.";
        console.error(error);
        return false;
    }
}

async function showSearchResults(searchTerm) {
    searchMessage.textContent = "Searching for movies…";

    try {
        const response = await fetch(`/movie/search/${encodeURIComponent(searchTerm)}`);
        if (!response.ok) {
            throw new Error(`HTTP ${response.status}`);
        }

        const movies = await response.json();
        resultsList.replaceChildren(...movies.map(createRatingRow));
        searchMessage.textContent = movies.length
            ? `${movies.length} ${movies.length === 1 ? "movie" : "movies"} found.`
            : "No movies found.";
    } catch (error) {
        searchMessage.textContent = "Could not load the search results. Try again.";
        console.error(error);
    }
}

async function showRecommendations() {
    const username = usernameInput.value.trim();
    const request = ++recommendationRequest;
    recommendationList.replaceChildren();

    if (!username) {
        recommendationMessage.textContent = "Enter your username to see recommendations.";
        return;
    }

    recommendationMessage.textContent = "Loading recommendations…";

    try {
        const response = await fetch(
            `/user/${encodeURIComponent(username)}/recommendations?n=10`,
            { cache: "no-store" }
        );
        const result = await response.json();
        if (request !== recommendationRequest) {
            return;
        }

        if (response.status === 404) {
            recommendationMessage.textContent =
                "Rate a movie with several community ratings to get recommendations.";
            return;
        }
        if (!response.ok) {
            throw new Error(`HTTP ${response.status}`);
        }

        for (const movie of result) {
            const item = document.createElement("li");
            item.textContent = movieTitle(movie);
            recommendationList.append(item);
        }

        recommendationMessage.textContent = result.length ? "" : "No recommendations found.";
    } catch (error) {
        if (request === recommendationRequest) {
            recommendationMessage.textContent = "Could not load recommendations. Try again.";
        }
        console.error(error);
    }
}


async function showRandomFilms() {
    const stage = document.querySelector("#random-movie-stage");

    try {
        const response = await fetch("/movie/random?n=10");

        if (!response.ok) {
            throw new Error(`HTTP ${response.status}`);
        }

        const movies = await response.json();

        if (movies.length === 0) {
            stage.textContent = "No films found.";
            return;
        }

        const group = document.createElement("div");
        group.className = "random-movie-group";

        for (const movie of movies) {
            const title = document.createElement("span");
            title.textContent = movie.title;

            if (movie.year != null) {
                title.textContent += ` (${movie.year})`;
            }

            if (movie.average_rating != null) {
                title.textContent += ` · ★ ${movie.average_rating}/5`;
            } else {
                title.textContent += " · not yet rated";
            }

            group.appendChild(title);
        }

        const copy = group.cloneNode(true);
        copy.setAttribute("aria-hidden", "true");

        const track = document.createElement("div");
        track.className = "random-movie-track";
        track.append(group, copy);

        stage.replaceChildren(track);

    } catch (error) {
        stage.textContent = "The films could not load.";
        console.error(error);
    }
}


usernameInput.value = localStorage.getItem("movieUsername") || "";
usernameInput.addEventListener("change", () => {
    localStorage.setItem("movieUsername", usernameInput.value.trim());
    showRecommendations();
});
showRecommendations();

if (resultsList) {
    const params = new URLSearchParams(window.location.search);
    const searchTerm = (params.get("title") || "").trim();
    if (searchTerm) {
        document.querySelector("#results-heading").textContent = `Search results for "${searchTerm}"`;
        showSearchResults(searchTerm);
    } else {
        searchMessage.textContent = "Enter a movie title on the home page to start a search.";
    }
} else {
    const recentMovies = JSON.parse(localStorage.getItem("selectedMovies") || "[]");
    const recentSection = document.querySelector("#recent-movies");
    if (recentMovies.length) {
        recentSection.querySelector(".movie-list").replaceChildren(...recentMovies.map(createRatingRow));
        recentSection.hidden = false;
    }

    showRandomFilms();
}
