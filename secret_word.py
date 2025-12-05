import abc
import pathlib
import random

import colorama


class SecretWord(abc.ABC):
    WORD_FILE_PATH: pathlib.Path = pathlib.Path(__file__).parent.resolve() / "words.txt"

    def __init__(self, word=None):
        if word is None:
            self._word: str = self.random_word()
        else:
            self._word = word.upper()

    @property
    def word(self):
        return self._word

    def check(self, word: str) -> bool:
        return word.upper() == self._word

    @property
    @abc.abstractmethod
    def formatted_word(self) -> str:
        pass

    @abc.abstractmethod
    def show_letters(self, guess: str | list[str]) -> str:
        pass

    @classmethod
    @abc.abstractmethod
    def random_word(cls) -> str:
        pass


class WordleWord(SecretWord):
    WORD_LENGTH = 5
    _EMPTY_WORD = f"{WORD_LENGTH * ' '}"
    _CORR_POS = (
        f"{colorama.Back.GREEN}{colorama.Fore.WHITE}"
        + f"{colorama.Style.BRIGHT}{{0}}{colorama.Style.RESET_ALL}"
    )
    _CORR_LTR = (
        f"{colorama.Back.YELLOW}{colorama.Fore.WHITE}{{0}}{colorama.Style.RESET_ALL}"
    )
    _WRNG_LTR = (
        f"{colorama.Back.LIGHTBLACK_EX}{colorama.Fore.WHITE}"
        + f"{{0}}{colorama.Style.RESET_ALL}"
    )

    def __init__(self, word=None):
        if (word is None) or (isinstance(word, str) and len(word) == self.WORD_LENGTH):
            super().__init__(word)
        else:
            raise ValueError("Wordle word must be 5 letters long or randomly selected")
        colorama.init()

    @property
    def formatted_word(self) -> str:
        out_string = ""
        for letter in self._word:
            out_string += self._CORR_POS.format(letter)
        return out_string

    def show_letters(self, guess: str | list[str]):
        out_string = ""
        if isinstance(guess, list):
            guess = "".join(guess)
        guess = guess.upper()

        if len(guess) != 0 and len(guess) != self.WORD_LENGTH:
            raise AttributeError("Wordle word guess must be 5 characters long")
        elif len(guess) == 0:
            guess = self._EMPTY_WORD

        for pos in range(0, self.WORD_LENGTH):
            if guess[pos] == self._word[pos]:
                out_string += self._CORR_POS.format(guess[pos])
            elif guess[pos] in self._word:
                out_string += self._CORR_LTR.format(guess[pos])
            else:
                out_string += self._WRNG_LTR.format(guess[pos])

        return out_string

    @classmethod
    def random_word(cls):
        with open(cls.WORD_FILE_PATH) as words_file:
            five_letter_words = []
            for word in words_file:
                clean_word = word.strip()
                if len(clean_word) == cls.WORD_LENGTH:
                    five_letter_words.append(clean_word.upper())
        return random.choice(five_letter_words)


class HangmanWord(SecretWord):
    _HIDDEN_CHAR = "_"

    def __init__(self, word=None):
        super().__init__(word)

    @property
    def formatted_word(self):
        return " ".join(self._word)

    def show_letters(self, guesses: str | list[str]):
        if isinstance(guesses, str):
            guesses = list(guesses.upper())
        else:
            guesses = [g.upper() for g in guesses]

        out = []
        for ch in self._word:
            if not ch.isalpha():
                out.append(ch)
            elif ch in guesses:
                out.append(ch)
            else:
                out.append(self._HIDDEN_CHAR)
        return " ".join(out)

    def check_letters(self, guesses):
        guesses = [g.upper() for g in guesses]
        for ch in set(self._word):
            if ch.isalpha() and ch not in guesses:
                return False
        return True

    @classmethod
    def random_word(cls):
        with open(cls.WORD_FILE_PATH) as f:
            words = [w.strip().upper() for w in f if w.strip()]
        return random.choice(words)
