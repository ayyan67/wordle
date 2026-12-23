from uuid import uuid4

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from game import score_guess

app = FastAPI()

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class NewGame(BaseModel):
    word_length: int = Field(ge=5, le=8)


class GuessRequest(BaseModel):
    guess: str


ANSWERS = {5: "apple", 6: "planet", 7: "kitchen", 8: "notebook"}
games = {}


@app.get("/")
def read_root():
    return {"message": "Start New Game"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.post("/games", status_code=201)
def setup_game(body: NewGame):
    game_id = str(uuid4())
    word_length = body.word_length
    games[game_id] = {
        "answer": ANSWERS[word_length],
        "word_length": word_length,
        "guesses": [],
        "status": "in_progress",
    }
    return {
        "game_id": game_id,
        "word_length": word_length,
        "max_guesses": word_length + 1,
        "status": games[game_id]["status"],
    }


@app.post("/games/{game_id}/guesses")
def submit_guess(game_id: str, body: GuessRequest):
    if game_id not in games:
        raise HTTPException(status_code=404, detail="Game not found")

    game = games[game_id]
    guess = body.guess.lower()

    if game["status"] != "in_progress":
        raise HTTPException(status_code=409, detail="Game already finished")

    if game["word_length"] != len(guess):
        raise HTTPException(status_code=422, detail="Incorrect guess length")

    result = score_guess(guess, game["answer"])
    game["guesses"].append({"guess": guess, "result": result})

    if guess == game["answer"]:
        game["status"] = "won"
    elif len(game["guesses"]) >= game["word_length"] + 1:
        game["status"] = "lost"

    response = {"guess": guess, "result": result, "status": game["status"]}

    if game["status"] != "in_progress":
        response["answer"] = game["answer"]

    return response


@app.get("/games/{game_id}")
def get_game(game_id: str):
    if game_id not in games:
        raise HTTPException(status_code=404, detail="Game not found")

    game = games[game_id]

    response = {
        "game_id": game_id,
        "word_length": game["word_length"],
        "max_guesses": game["word_length"] + 1,
        "guesses": game["guesses"],
        "status": game["status"],
    }

    if game["status"] != "in_progress":
        response["answer"] = game["answer"]

    return response
