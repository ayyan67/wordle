const API_URL = 'http://localhost:8000'

async function request(path, options) {
  const response = await fetch(`${API_URL}${path}`, options)
  const data = await response.json()
  if (!response.ok) throw new Error(data.detail)
  return data
}

export function createGame(wordLength) {
  return request('/games', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ word_length: wordLength }),
  })
}

export function submitGuess(gameId, guess){
      return request(`/games/${gameId}/guesses`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({guess}),
  }) 
}


export function getGame(gameId){
      return request(`/games/${gameId}`
      ) 
}