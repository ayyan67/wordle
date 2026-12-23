from collections import Counter

def score_guess(guess, answer):

    result = ["gray"] * len(answer)
    remaining = Counter(answer)

    for i in range(len(answer)):

        if guess[i] == answer[i]:
            result[i] = "green"
            remaining[answer[i]] -= 1

    for i in range(len(answer)):

        if result[i] != "green":

            if remaining[guess[i]] > 0:
                result[i] = "yellow"
                remaining[guess[i]] -= 1

    return result