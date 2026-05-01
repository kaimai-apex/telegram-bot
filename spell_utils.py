from __future__ import annotations

import re
from dataclasses import dataclass

from spellchecker import SpellChecker


WORD_RE = re.compile(r"[A-Za-z']+|[^A-Za-z']+")


@dataclass
class SpellResult:
    original: str
    corrected: str
    changed: bool


class SpellTool:
    def __init__(self) -> None:
        self._checker = SpellChecker()

    def correct_text(self, text: str) -> SpellResult:
        tokens = WORD_RE.findall(text)
        corrected_tokens: list[str] = []
        changed = False

        for token in tokens:
            if token.isalpha() or ("'" in token and any(c.isalpha() for c in token)):
                corrected = self._checker.correction(token.lower())
                if corrected:
                    corrected = self._apply_case(token, corrected)
                    if corrected != token:
                        changed = True
                    corrected_tokens.append(corrected)
                    continue
            corrected_tokens.append(token)

        corrected_text = "".join(corrected_tokens)
        return SpellResult(original=text, corrected=corrected_text, changed=changed)

    @staticmethod
    def _apply_case(original: str, corrected: str) -> str:
        if original.isupper():
            return corrected.upper()
        if original.istitle():
            return corrected.title()
        return corrected
