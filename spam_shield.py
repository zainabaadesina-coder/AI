SPAM_WORDS = {

"free": 2, "winner": 3, "won": 3, "prize": 3, "lottery": 3,

"urgent": 2, "click": 2, "claim": 2, "cash": 2, "verify": 2,

"congratulations": 2, "offer": 1, "limited": 1, "now": 1, "account": 1,

}
THRESHOLD = 4     # a score at or above this means SPAM
USE_LEET = False  # "Break it" step: set to True to catch W1NNER, cl1ck, pr1ze

LEET = str.maketrans("13450@$", "ieasoas")  # 1->i, 3->e, 4->a, 5->s, 0->o, @->a, $->s
PUNCTUATION = ".,!?:;\"'()"


def clean_word(word):
    word = word.lower()
    if USE_LEET:
        word = word.translate(LEET)
    word = word.strip(PUNCTUATION)

def tokenize(message):
    words = []
    for word in message.split():
        cleaned = clean_word(word)
        if cleaned:
           words.append(cleaned)
    return words

def spam_score(message):
    score = 0
    for word in tokenize(message):
        score += SPAM_WORDS.get(word, 0)
    return score

def classify(message):
    if spam_score(message) >= THRESHOLD:
        return "SPAM"
    return "SAFE"

def explain(message):
    return [word for word in tokenize(message) if  word in SPAM_WORDS]

TEST_MESSAGES = [

("Congratulations! You WON a free iPhone. Click now to claim", "SPAM"),

("URGENT: verify your account or it will be blocked", "SPAM"),

("Claim your cash prize before midnight", "SPAM"),

("Hey, are we still meeting at 5?", "SAFE"),

("Your free coding class starts at 5 PM today", "SAFE"),

("Mom says dinner is ready, come down now", "SAFE"),

("W1NNER!!! cl1ck here for your pr1ze", "SPAM"),

("Limited offer: free cash for new users, claim now", "SPAM"),

("Click the link in the class group to join the free quiz now", "SAFE"),

("Your bank account statement for March is ready", "SAFE"),

]

def run_tests():
    correct = false_positive = false_negative = 0
    for message, expected in TEST_MESSAGES:
        result = classify(message)
        if result == expected:
            correct += 1
        elif result == "SPAM" and expected == "SAFE":
            false_positive += 1
        elif result == "SAFE" and expected == "SPAM":
            false_negative += 1
            mark = "FN"
        print(f"[{mark}] (score={score}) expected={expected:4} got={result:4} | {message}")

    total = len(TEST_MESSAGES)
    print(f"\nSummary: {correct}/{total} correct | FP: {false_positive} | FN: {false_negative}")


if __name__ == "__main__":
    run_tests()
