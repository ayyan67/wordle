import { useState} from 'react'
import { createGame } from './api'
import './App.css'

const API_URL = 'http://localhost:8000'

function App() {
  const [game, setGame] = useState(null)
  const [error, setError] = useState('')
  async function handleNewGame() {

    try{
    const data = await createGame(5)
    setError('')
    setGame(data)
    } catch (err) {
      setError(err.message)
    }
  }

  return (
    <>
      <h1>Wordle</h1>
      <button onClick={handleNewGame}>New game</button>
      {error && <p>{error}</p>}
      {game && <p>You have {game.max_guesses} guesses</p>}
    </>
  )
}

export default App
