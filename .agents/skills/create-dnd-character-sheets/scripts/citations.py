"""Remove print locators without stripping edition, SRD or gameplay numbers."""
import re

NUMBER = r"\d+(?:[ \t]*(?:[-–—,]|to)[ \t]*\d+)*"
LOCATOR = re.compile(
    rf"(?i)(?P<comma>,?[ \t]*)(?P<open>\()?\b(?:pp?\.|pgs?\.|pages?\b)[ \t]*{NUMBER}(?(open)\))"
)


def clean(value):
    if isinstance(value, list):
        return [clean(item) for item in value]
    if isinstance(value, dict):
        return {key: clean(item) for key, item in value.items()}
    if isinstance(value, str):
        def strip(match):
            # Keep ordinary navigation such as "see page 2" and layout headings.
            prefix = value[:match.start()].rsplit("\n", 1)[-1].strip()
            if not prefix or re.search(r"(?i)\b(?:on|see|to|sheet|template|from|at|turn)\s*$", prefix):
                return match.group()
            return ""
        return LOCATOR.sub(strip, value)
    return value
