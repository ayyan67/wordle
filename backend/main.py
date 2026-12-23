from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from game import score_guess
from pydantic import BaseModel, Field
from uuid import uuid4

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
    word_length: int = Field(ge = 5, le = 8)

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
    games[game_id] = {"answer":ANSWERS[word_length],"word_length": word_length, "guesses":[], "status": "in_progress"}
    return {"game_id": game_id, "word_length":word_length, "max_guesses": word_length+1, "status": games[game_id]["status"],}

@app.post("/games/{game_id}/guesses")
def submit_guess(game_id: str, body: GuessRequest):
    if game_id not in games:
        raise HTTPException(status_code=404, detail="Game not found")

    game = games[game_id]
    guess = body.guess.lower()

    # 1. game already over? raise a 409
    if game["status"] == "won" or game["status"] == "lost":
        raise HTTPException(status_code=409, detail= "Game already finished")
    # 2. wrong length? raise a 422
    if game["word_length"] != len(guess):
        raise HTTPException(status_code=422, detail= "Incorrect guess length")
    # 3. score the guess
    result = score_guess(guess,game["answer"])
    # 4. add the guess and its result to game["guesses"]
    game["guesses"].append({"guess": guess, "result": result})
    # 5. update game["status"] if they won or ran out of turns
    if guess == game["answer"]:
        game["status"] = "won"
    elif len(game["guesses"]) >= game["word_length"] + 1:
        game["status"] = "lost"
    # 6. return guess, result and status
    return {"guess": guess, "result": result, "status": game["status"]}